--!strict
-- Plots (S3): workspace.Plots.Plot_<i> (Model, Persistent; attributes OwnerUserId = 0, OwnerName = "", PlotIndex).
-- Base: Classic Stud slab raised RAISE above WorldConfig.PLOT_TOP_Y (top 2.4), so it never shares a plane with the hub
-- floor (top 2.0). Day 10, a pen: Pedestal_<k> at WorldConfig.PedestalPosition (+ RAISE) is an invisible data carrier
-- with Attachment PetSocket, the CONTRACTS section 5 attributes and Sign; PedestalVisual_<k> is the nest over it. The pets
-- walk round the middle (drawn by each client). Banner is an invisible part that carries the owner's floating face, name
-- and $/s; a fence in the plot colour all round, with a gate gap in the front, that grows with the owner's Pen Income. In front
-- of the pen on the hub floor stand the Workshop (TrainRig, WorldConfig.Train) and, on the other side of the way in, the sign that
-- sells Pen Income (PenSign; owner, 2026-12-26). No other signs, boards or plot numbers (owner, 2026-12-21, after asking more than
-- three times).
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
local BASE = RGB(126, 212, 84)
local WHITE = RGB(248, 248, 255)
local NEST = Vector3.new(3.6, 0.5, 3.6)
-- the plants in a pen (2026-12-26): kind, plot-local X and Z as shares of the half slab, turned, size. Along the fence, outside the
-- pets' walk (WorldConfig.Pen) and the gate; none collides. The folder's name is the one Performance Mode draws only from near
local GREENS: { { any } } = {
	{ "Bush", -0.78, 0.78, 30, 0.9 },
	{ "Bush", 0.8, 0.76, 200, 0.8 },
	{ "Tuft", -0.42, 0.84, 80, 1 },
	{ "Tuft", 0.84, 0.3, 140, 1.1 },
	{ "Tuft", -0.84, -0.2, 260, 1 },
	{ "Tuft", 0.76, -0.8, 20, 0.95 },
	{ "Tuft", -0.76, -0.8, 310, 1.05 },
}

-- Heights on the slab (slab top = topY): nest topY - 0.05 .. topY + 0.45, fence posts topY - 0.15 .. topY + 3.05, back rails
-- centred topY + 1.15 / 2.35, side rails topY + 1.23 / 2.43 (side rails stop 0.45 short of the corner posts' centre
-- line, so they never touch the back rails).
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
	Util.Studs(ctx, base, "CheckerStud", 12) -- three mown squares to a side of the gate, smaller than the plaza's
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
		-- the pet's floating name and $/s: off until WorldBillboards fills it
		Util.Sign(ped, "", "", 7, 3, 2.2, { Station = "Pedestal", PlotIndex = i, Slot = k }).Enabled = false
	end

	-- Fence, 1 stud inside the slab edge, with the gate gap in the front, built for 44 studs (its Tint object takes the plot colour).
	-- Owner, 2026-12-24: it has looks like the training gate's below. "Fence" holds one Model a look (WorldConfig.PenLooks), the
	-- first shown, the others hidden (Transparency 1); one that is not in Assets yet is left out. Flight/PenStations shows the owner's
	local inset = 1
	local edge = half.X - inset
	local fence = Util.Model("Fence", m)
	for k, step in WC.PenLooks do
		local look = Util.Asset(ctx, "Props", step.Look)
		if look then
			look:ScaleTo(look:GetScale() * size.X / 44)
			look:PivotTo(pcf * CFrame.new(0, topY - 0.05, 0))
			for _, d in look:GetDescendants() do
				if d:IsA("BasePart") then
					if d:GetAttribute("Kind") == "tint" then
						d.Color = accent
					end
					if k > 1 then
						d.Transparency = 1
					end
				end
			end
			look.Parent = fence
		end
	end
	local plants = Util.Folder("GroundPlants", m)
	for _, g in GREENS do
		local plant = Util.Asset(ctx, "Props", "HubGround" .. g[1])
		if plant then
			plant:ScaleTo(plant:GetScale() * g[5])
			plant:PivotTo(pcf * CFrame.new(g[2] * half.X, topY - 0.05, g[3] * half.Z) * CFrame.Angles(0, math.rad(g[4]), 0))
			for _, d in plant:GetDescendants() do
				if d:IsA("BasePart") then
					d.CastShadow = false
				end
			end
			plant.Parent = plants
		end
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

	-- Day 19 (owner on the review canvas: "Has to be something related to flying but still creative and intuitive"): flap
	-- training happens in front of the pen, left of the gate (WorldConfig.Train): a whirl of wind with a dragon round it who
	-- grows with the owner's upgrades. TrainRig holds one Model a look (WorldConfig.Train.Stages, from
	-- tools/art/hub_portal.py), each with its origin on Rig and its front (-Z) to the plaza: the first is built shown, the
	-- others hidden (Transparency 1, and so are the closed eyes, <Look>Lids, of all), and Flight/PenStations shows the owner's
	-- and moves it. None of it collides (owner: "Too many small objects in the hub that you run into"). TrainRoot holds the
	-- owner's floating "+N / COIN" (TFA-19's "+137M XP / rep") over the station.
	local TR = WC.Train
	local rig = Util.Asset(ctx, "Props", "Workshop")
	if rig then
		local holder = Util.Model("TrainRig")
		local at = pcf * CFrame.new(TR.Rig.X, WC.PLOT_TOP_Y, TR.Rig.Z) -- PLOT_TOP_Y is the hub floor's top
		holder.WorldPivot = at
		for k, stage in TR.Stages do
			local look = if k == 1 then rig else Util.Asset(ctx, "Props", stage.Look)
			if look then
				look:PivotTo(at)
				for _, d in look:GetDescendants() do
					if d:IsA("BasePart") and (k > 1 or d.Name == stage.Look .. "Lids") then
						d.Transparency = 1
					end
				end
				look.Parent = holder
			end
		end
		holder.Parent = m
	end
	-- the owner's "+N / COIN" sign over the station; a coin of the training pays what a flap paid
	local trainRoot = Util.Anchor("TrainRoot", pcf * Vector3.new(TR.Rig.X, WC.PLOT_TOP_Y + 20, TR.Rig.Z), m)
	local padSign = Util.Sign(trainRoot, "+1 / COIN", "", 9, 2.2, 0, { Station = "Train", PlotIndex = i })
	padSign.Enabled, padSign.MaxDistance = false, 150 -- the farthest pens' stations are 110 studs from the return point

	-- the pen's sign: the model (tools/art/hub_portal.py, its posts and frame in the plot colour), over all of its board the
	-- see-through Board, which UI/PenBoard writes on (BoardBack: the white panel behind, seen from inside the pen), and over it, at the coin, the prompt (at its feet it was under the edge of the screen for who stood close, 2026-12-26), built off: only the owner's client turns it on
	local sign = Util.Asset(ctx, "Props", "PenSign")
	if sign then
		local at = pcf * CFrame.new(WC.PenSign.At + Vector3.new(0, WC.PLOT_TOP_Y, 0)) * CFrame.Angles(0, math.rad(WC.PenSign.Turn), 0)
		local face = sign:GetAttribute("Board") :: Vector3 -- width, height, how high its middle is
		sign:PivotTo(at)
		for _, d in sign:GetDescendants() do
			if d:IsA("BasePart") and d:GetAttribute("Kind") == "tint" then
				d.Color = accent
			end
		end
		local board = Part({ Name = "Board", Size = Vector3.new(face.X + 0.8, face.Y + 0.8, 0.1), CFrame = at * CFrame.new(0, face.Z, -0.68), Color = WHITE, Transparency = 1, Shadow = false, Parent = sign })
		local back = Part({ Name = "BoardBack", Size = Vector3.new(face.X - 2.1, face.Y, 0.1), CFrame = at * CFrame.new(0, face.Z, 0.58) * CFrame.Angles(0, math.pi, 0), Color = WHITE, Transparency = 1, Shadow = false, Parent = sign })
		board.CanQuery, back.CanQuery = true, true -- a click finds them
		sign.Parent = m
		local pr = Util.Prompt(Util.Anchor("PenSignPrompt", (at * CFrame.new(0, face.Z + face.Y / 2 + 0.6, -1.2)).Position, m), "PenIncome", "Buy", "Pen Income", { PlotIndex = i })
		pr.Enabled, pr.MaxActivationDistance = false, WC.PenSign.Reach
	end

	-- the owner's floating face, name and $/s over the back of the pen (TFA-19, TFA-21); a free plot shows nothing
	local board = Part({ Name = "Banner", Size = Vector3.one, CFrame = CFrame.new(WC.BannerPosition(i) + Vector3.new(0, 12, 0)), Color = accent, Transparency = 1, Shadow = false, Parent = m })
	local owner = Util.Sign(board, "", "", 18, 12, 0, { PlotIndex = i })
	owner.Enabled, owner.MaxDistance = false, 220 -- readable from the plaza, like TFA-21's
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
