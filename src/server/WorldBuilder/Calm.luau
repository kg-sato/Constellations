--!strict
-- Calm (2026-12-31, owner: "the flying areas has currently too many things going on so we should simplyfy it a little more"): what of a
-- section's decor stands in the sky. Corridor builds a section as before; here the whole of it goes to ServerStorage.CorridorSpare.Zone_<n>, untouched, and
-- a quieter copy takes its place in workspace.SkyCorridor.FloatingDecor:
--   the way is cut into stretches, four in turn: a group of one kind of prop on one side, one hoop round the way, a group of the other kind on the
--   other side, one pair of large props left and right. Nothing else: no small accents, nothing over or under the way.
--   a hoop wears the section's dark tone, so only what he shall fly through is gold; so do two of three lamps in the walls, and the walls themselves are
--   a shade deeper than the haze behind them.
-- Undo() brings the old sections back. tools/calm_sections.py runs it in Edit; Corridor.Build calls Apply at its end.
-- Never touched: gates, storm clouds, walls' and floors' places, the big thing on the horizon (Hero).
local ServerStorage = game:GetService("ServerStorage")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local CorridorMath = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("CorridorMath")) :: any
local ZonesConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("ZonesConfig")) :: any

local RGB = Color3.fromRGB
local SMOOTH = Enum.Material.SmoothPlastic
local NEON = Enum.Material.Neon

-- Kinds = the two groups, Hero = the one great thing (the largest of that name stays where it is), Small = its accents' name inside another prop,
-- Hoop = what in a Beat goes round (or over) the way and Pair = what stands beside it, Tone = the hoop's colour (times its own), Dark = a lamp that is out, Wall = times the walls' own
-- tones, Lamp = the colour of the wall lamps that stay on, where theirs is a ring's gold
type Rule = { Kinds: { string }, Hero: string, Small: string, Hoop: string, Pair: string, Tone: Color3, Dark: Color3, Wall: Color3, Lamp: Color3? }
local RULES: { [number]: Rule } = {
	[2] = { Kinds = { "CandyIsle", "Pagoda" }, Hero = "RainbowMega", Small = "Puff", Hoop = "RainbowArch", Pair = "CrystalPagoda", Tone = RGB(186, 166, 210), Dark = RGB(196, 150, 214), Wall = RGB(232, 218, 240) },
	[3] = { Kinds = { "Spire", "StormCitadel" }, Hero = "StormCitadel", Small = "Puff", Hoop = "TeslaArc", Pair = "BasaltSpire", Tone = RGB(150, 160, 200), Dark = RGB(48, 70, 120), Wall = RGB(196, 200, 222) },
	[4] = { Kinds = { "StationModule", "FacetedPlanet" }, Hero = "FacetedPlanet", Small = "LunarAsteroid", Hoop = "TrussRing", Pair = "StationModule", Tone = RGB(96, 112, 176), Dark = RGB(44, 58, 122), Wall = RGB(176, 186, 224) },
	[5] = { Kinds = { "MoonRock", "MoonArch" }, Hero = "BigMoon", Small = "Ice", Hoop = "LunarAsteroid", Pair = "MoonTempleArch", Tone = RGB(130, 134, 176), Dark = RGB(92, 98, 150), Wall = RGB(196, 200, 226) },
	[6] = { Kinds = { "RuinPillar", "CosmicCrystal" }, Hero = "GalaxyMonolith", Small = "CrystalComet", Hoop = "ArmillaryRing", Pair = "RuinPillar", Tone = RGB(96, 70, 176), Dark = RGB(76, 46, 130), Wall = RGB(186, 172, 214), Lamp = RGB(126, 92, 190) },
	[7] = { Kinds = { "LavaSpire", "MagmaIsle" }, Hero = "VolcanoMega", Small = "MagmaBoulder", Hoop = "DragonRibs", Pair = "LavaSpire", Tone = RGB(150, 110, 116), Dark = RGB(112, 40, 26), Wall = RGB(206, 176, 176), Lamp = RGB(196, 62, 20) },
	[8] = { Kinds = { "FrostIsle", "IceCrystal" }, Hero = "SaturnGiant", Small = "FrozenComet", Hoop = "IceBlockRing", Pair = "FrostIsle", Tone = RGB(120, 142, 200), Dark = RGB(104, 146, 206), Wall = RGB(200, 212, 236) },
	[9] = { Kinds = { "TechPlate", "UfoSaucer" }, Hero = "Mothership", Small = "UfoSaucer", Hoop = "HullGate", Pair = "TechPlate", Tone = RGB(130, 124, 176), Dark = RGB(44, 78, 118), Wall = RGB(182, 178, 214) },
	[10] = { Kinds = { "StretchRock", "WreckShard" }, Hero = "BlackHoleMega", Small = "PhotonOrb", Hoop = "LensRing", Pair = "StretchRock", Tone = RGB(120, 96, 150), Dark = RGB(92, 50, 96), Wall = RGB(196, 180, 210) },
	[11] = { Kinds = { "TempleIsle", "ColumnRow" }, Hero = "OlympusPeak", Small = "LaurelCloud", Hoop = "TeslaArc", Pair = "ColumnRow", Tone = RGB(214, 200, 176), Dark = RGB(150, 148, 170), Wall = RGB(168, 172, 202), Lamp = RGB(120, 130, 190) },
	[12] = { Kinds = { "GlassObelisk", "StarChartDisc" }, Hero = "PantheonDome", Small = "StarLantern", Hoop = "SignRing", Pair = "GlassObelisk", Tone = RGB(110, 140, 156), Dark = RGB(46, 104, 120), Wall = RGB(190, 206, 214) },
	[13] = { Kinds = { "HourglassIsle", "FossilRib" }, Hero = "GrandHourglass", Small = "SundialStone", Hoop = "CogRing", Pair = "FossilRib", Tone = RGB(150, 116, 110), Dark = RGB(120, 84, 62), Wall = RGB(214, 194, 190) },
	[14] = { Kinds = { "LeafIsle", "BranchBridge" }, Hero = "WorldTreeCrown", Small = "LanternFruit", Hoop = "VineHoop", Pair = "BranchBridge", Tone = RGB(110, 140, 120), Dark = RGB(60, 96, 60), Wall = RGB(190, 206, 192), Lamp = RGB(112, 122, 70) },
	[15] = { Kinds = { "ReefIsle", "ShellSpire" }, Hero = "GreatPearl", Small = "PearlStar", Hoop = "TideRing", Pair = "ShellSpire", Tone = RGB(120, 150, 184), Dark = RGB(60, 130, 156), Wall = RGB(200, 214, 224) },
	[16] = { Kinds = { "FirstIsle", "DawnShard" }, Hero = "NewbornSun", Small = "LightSeed", Hoop = "HaloRing", Pair = "DawnShard", Tone = RGB(150, 120, 170), Dark = RGB(150, 112, 120), Wall = RGB(222, 206, 226) },
}
-- section 1 is what one sees from the lawn, the same left and right: only its loose clouds and what hangs over and under the way go
local FIRST = { Drop = "Cloud", Small = "Puff", Dark = RGB(120, 170, 90), Wall = RGB(224, 232, 224) }

local STRETCH = 175 -- studs of a stretch; from section 13 on, where he is twice as fast, STRETCH_FAST
local STRETCH_FAST = 340
local GATE_WALL_DEEP = 90 -- (Corridor) nothing stands in the wall round the next gate
-- a group: how wide each of the four may be (it stands between the way, 100 off its middle, and the walls, 195), how far off the way's edge, how high
local BESIDE = { { 78, 10, -6 }, { 54, 32, 22 }, { 42, 14, -26 }, { 34, 40, 4 } }

local Calm = {}

local function where(m: Model): (number, number, number, number)
	local cf, size = m:GetBoundingBox()
	local s, ox, oy = CorridorMath.toCorridor(cf.Position)
	return s, ox, oy, math.max(size.X, size.Y, size.Z)
end

-- m with the middle of its box at `to`, turned half round when it goes to the other side
local function moveTo(m: Model, to: Vector3, turned: boolean)
	local at = m:GetBoundingBox().Position
	local move = CFrame.new(to) * CFrame.Angles(0, if turned then math.pi else 0, 0) * CFrame.new(-at)
	m:PivotTo(move * m:GetPivot())
	for _, d in m:GetDescendants() do
		local c, a = d:GetAttribute("SpinCenter"), d:GetAttribute("SpinAxis")
		if typeof(c) == "Vector3" then
			d:SetAttribute("SpinCenter", move * c)
			if typeof(a) == "Vector3" then
				d:SetAttribute("SpinAxis", move:VectorToWorldSpace(a))
			end
		end
	end
end

-- a cluster without the small accents round it: they were built after the prop itself
local function bare(m: Model, small: string)
	local kids = m:GetChildren()
	for i = #kids, 2, -1 do
		if kids[i].Name ~= small then
			break
		end
		kids[i]:Destroy()
	end
end

-- tone = times its own colours; lamp = what becomes of its lamps: a colour (they are out), or a number times their own light
local function tint(root: Instance, tone: Color3, lamp: Color3 | number)
	for _, d in root:GetDescendants() do
		if d:IsA("BasePart") and d.Transparency < 1 then
			if d.Material == NEON then
				if typeof(lamp) == "Color3" then
					d.Material, d.Color = SMOOTH, lamp
				else
					local k = if math.min(d.Color.R, d.Color.G, d.Color.B) > 0.55 then 0.45 * lamp else lamp -- (Neon is about three times as bright as its colour: a pale one was a bare white board)
					d.Color = Color3.new(d.Color.R * k, d.Color.G * k, d.Color.B * k)
				end
			else
				d.Color = Color3.new(d.Color.R * tone.R, d.Color.G * tone.G, d.Color.B * tone.B)
			end
		end
	end
end

local function shine(root: Instance, color: Color3)
	for _, d in root:GetDescendants() do
		if d:IsA("BasePart") and d.Material == NEON then
			d.Color = color
		end
	end
end

local function walls(f: Instance, tone: Color3, dark: Color3, lamp: Color3?)
	for _, name in { "SectionWalls", "SectionFloor" } do
		local all = f:FindFirstChild(name)
		for i, w in if all then all:GetChildren() else {} do
			if string.match(w.Name, "^GateWall") then
				continue
			end
			local lit = name == "SectionWalls" and i % 3 == 2
			tint(w, tone, if lit then 1 else dark)
			if lit and lamp then
				shine(w, lamp)
			end
			local bolts = w:FindFirstChild("SpireLight", true)
			if bolts and not lit then
				bolts:Destroy()
			end
		end
	end
end

-- the Beat among `list` nearest to s that has a child of that name, taken out of the list
local function nearest(list: { Model }, s: number, child: string, within: number): Model?
	local best: number?, how = nil, within
	for i, m in list do
		local off = math.abs(where(m) - s)
		if off < how and m:FindFirstChild(child) then
			best, how = i, off
		end
	end
	return if best then table.remove(list, best) else nil
end

local function quiet(f: Instance, zone: any, rule: Rule)
	local keep: { [Instance]: boolean } = {}
	for _, name in { "SectionWalls", "SectionFloor", "CloudSea" } do
		local x = f:FindFirstChild(name)
		if x then
			keep[x] = true
		end
	end
	local pool: { [string]: { any } }, beats: { Model }, hero, heroSize = {}, {}, nil :: Model?, 0
	for _, m in f:GetChildren() do
		if not m:IsA("Model") or keep[m] then
			continue
		elseif m.Name == "Beat" then
			table.insert(beats, m)
		else
			local _, _, _, size = where(m)
			if m.Name == rule.Hero and size > heroSize then
				hero, heroSize = m, size
			end
		end
	end
	if hero then
		keep[hero] = true
		if zone.Id == 9 then -- its belly was one flat glaring disc over the way
			tint(hero, Color3.new(1, 1, 1), rule.Dark)
		elseif (zone.Id == 7 or zone.Id == 14) and rule.Lamp then -- its lava, its windows were as yellow as the rings
			shine(hero, rule.Lamp)
		end
	end
	for _, m in f:GetChildren() do
		if m:IsA("Model") and not keep[m] and table.find(rule.Kinds, m.Name) then
			bare(m, rule.Small)
			local s, ox, _, size = where(m)
			pool[m.Name] = pool[m.Name] or {}
			table.insert(pool[m.Name], { m = m, s = s, ox = ox, size = size })
		end
	end

	local s0, sEnd = zone.StartS, zone.EndS - (if zone.Id < #ZonesConfig.List then GATE_WALL_DEEP else 0)
	local want = if zone.Id > 12 then STRETCH_FAST else STRETCH
	local n = math.max(3, math.floor((sEnd - s0) / want + 0.5))
	local long = (sEnd - s0) / n
	local side, group = if zone.Id % 2 == 0 then -1 else 1, 0
	for k = 1, n do
		local mid = s0 + (k - 0.5) * long
		local turn = (k - 1) % 4
		if turn == 1 then -- a hoop round the way, alone
			local m = nearest(beats, mid, rule.Hoop, math.huge)
			if m then
				keep[m] = true
				if rule.Hoop ~= "LunarAsteroid" and rule.Hoop ~= "TeslaArc" then
					for _, c in m:GetChildren() do
						if c.Name == rule.Pair then
							c:Destroy()
						end
					end
				end
				tint(m, rule.Tone, if rule.Hoop == "TeslaArc" then 1 else rule.Dark)
			end
		elseif turn == 3 then -- a pair left and right
			local m = nearest(beats, mid, rule.Pair, math.huge)
			if m then
				keep[m] = true
				for _, c in m:GetChildren() do -- only what stands beside the way (in section 16 a beam of light went across from one to the other)
					if c.Name ~= rule.Pair then
						c:Destroy()
					end
				end
			end
		else
			group += 1
			local all = pool[rule.Kinds[(group - 1) % #rule.Kinds + 1]] or {}
			table.sort(all, function(a, b)
				return a.size > b.size
			end)
			-- the largest first, but of the same size the nearest: every group begins with one large one
			local mine: { any } = {}
			for i = 1, math.min(#BESIDE, #all) do
				table.insert(mine, table.remove(all, if i == 1 then 1 else math.max(1, #all // 2)))
			end
			local s = mid - long * 0.25
			for i, p in mine do
				local wide, off, up = table.unpack(BESIDE[i])
				if p.size > wide then
					p.m:ScaleTo(p.m:GetScale() * wide / p.size)
					p.size = wide
				end
				local r = p.size / 2
				if i > 1 then
					s += 0.8 * r
				end
				local at = math.clamp(s, s0 + r + 14, sEnd - r - 14)
				moveTo(p.m, CorridorMath.worldPos(at, side * (CorridorMath.HALF_WIDTH + r + off), up), p.ox * side < 0)
				keep[p.m] = true
				tint(p.m, Color3.new(1, 1, 1), if zone.Id == 9 then RGB(64, 150, 176) else 0.6) -- (a saucer's beam is a flat board)
				s += 0.8 * r + 6
			end
			side = -side
		end
	end
	for _, m in f:GetChildren() do
		if not keep[m] then
			m:Destroy()
		end
	end
	walls(f, rule.Wall, rule.Dark, rule.Lamp)
end

local function first(f: Instance)
	for _, m in f:GetChildren() do
		if m:IsA("Model") and m.Name ~= "Beat" and not string.match(m.Name, "^Section") and m.Name ~= "CloudSea" then
			local _, ox = where(m)
			if m.Name == FIRST.Drop or math.abs(ox) < CorridorMath.HALF_WIDTH then
				m:Destroy()
			else
				bare(m, FIRST.Small)
			end
		end
	end
	walls(f, FIRST.Wall, FIRST.Dark)
end

local function decor(): Instance
	return workspace:WaitForChild("SkyCorridor"):WaitForChild("FloatingDecor")
end

local function count(f: Instance): (number, number)
	local parts = 0
	for _, d in f:GetDescendants() do
		if d:IsA("BasePart") then
			parts += 1
		end
	end
	return #f:GetChildren(), parts
end

-- only = section numbers (nil = all). The whole section waits in the spare; every call begins from it again
function Calm.Apply(only: { number }?): string
	local spare = ServerStorage:FindFirstChild("CorridorSpare") or Instance.new("Folder")
	spare.Name, spare.Parent = "CorridorSpare", ServerStorage
	local out = {}
	for _, zone in ZonesConfig.List do
		if only and not table.find(only, zone.Id) then
			continue
		end
		local name = "Zone_" .. zone.Id
		local now, whole = decor():FindFirstChild(name), spare:FindFirstChild(name)
		if whole and now then
			now:Destroy()
		else
			whole = now
		end
		assert(whole, name .. " is missing")
		whole.Parent = spare
		local f = whole:Clone()
		if zone.Id == 1 then
			first(f)
		else
			quiet(f, zone, RULES[zone.Id])
		end
		f.Parent = decor()
		local a, b = count(whole)
		local c, d = count(f)
		table.insert(out, string.format("%s things %d -> %d, parts %d -> %d", name, a, c, b, d))
	end
	return table.concat(out, "\n")
end

function Calm.Undo(only: { number }?): string
	local spare, n = ServerStorage:FindFirstChild("CorridorSpare"), 0
	for _, whole in if spare then spare:GetChildren() else {} do
		if not only or table.find(only, tonumber(string.match(whole.Name, "%d+")) or 0) then
			local now = decor():FindFirstChild(whole.Name)
			if now then
				now:Destroy()
			end
			whole.Parent = decor()
			n += 1
		end
	end
	return n .. " sections as they were"
end

return Calm
