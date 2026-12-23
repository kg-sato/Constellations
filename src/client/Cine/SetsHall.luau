--!nocheck
-- Cine/SetsHall (2026-12-21, docs/FILM_PLAN.md row 5): a finished index page. He flies through a gate 300 studs tall into the Hall
-- of Wings, 670 studs of colonnade where that section's pets stand as stone giants. Each one bursts out of its stone as he
-- passes it, and turns to look after him. At the end, in the round temple, the last statue is still dark: himself, his own wings folded. The light climbs it
-- from the feet to the crown, the wings open, and the reward is his.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = ReplicatedStorage:WaitForChild("Config")
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local ZonesConfig = require(Config:WaitForChild("ZonesConfig"))
local EventsConfig = require(Config:WaitForChild("EventsConfig"))
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))
local FXKit = require(script.Parent.Parent:WaitForChild("Flight"):WaitForChild("FXKit"))
local State = require(script.Parent.Parent:WaitForChild("ClientState"))
local Sets = require(script.Parent:WaitForChild("Sets"))

local Hall = { Slot = "Hall" }

local R, TX = FXKit.recipe, FXKit.T
local V, CF = Vector3.new, CFrame.new
local smooth, span = Sets.Smooth, Sets.Span
local WHITE, GOLD, GILT = Color3.new(1, 1, 1), Color3.fromRGB(244, 170, 44), Color3.fromRGB(255, 190, 72) -- GILT = the wings' gold, which mirrors nothing
local STONE, NIGHT, ASLEEP = Color3.fromRGB(120, 124, 156), Color3.fromRGB(46, 48, 74), Color3.fromRGB(184, 186, 212) -- they sleep as marble, a shade under the hall's own
local BAY, FIRST, BAYS = 84, -78, 8
local ROUND, LAND = V(0, -0.35, -840), V(0, -0.35, -738) -- the temple's middle, and where he lands before its steps
local DAY = Color3.fromRGB(255, 246, 232)
local ASIDE = 72 -- the giants stand this far from the middle, inside the columns
local TALL = 108 -- studs from the giant's feet to the top of its head
local NOD = {} -- his head's own movement

local SEA = -66 -- the hall floats this close over the clouds
local PACE = { 1.2, 1.2, 1.26, 1.15, 1.2, 1.2, 1.2, 1.15, 1.2, 1.1 } -- real seconds a scene second takes, shot by shot

local K = { gate = 1.5, land = 7, hush = 7.5, rise = 8.55, open = 9.4, snap = 9.72, face = 10.05, hero = 11.1, Length = 13.7 }
local OUT = { V(96, 96, 640), V(52, 40, 430), V(16, 34, 300), V(0, 66, 90), V(0, 66, 0) }
local IN = { V(0, 66, 0), V(-15, 52, -120), V(15, 42, -260), V(-15, 38, -400), V(14, 34, -540), V(3, 20, -672), V(0, 5, -726), V(0, 3, -738) }

local function bayZ(i)
	return FIRST - BAY * i
end

function Hall.Build(w)
	local S = { run = {} }
	S.sun = Sets.Parts(w.Prop("HallGate", CF(0, 0, 0) * CFrame.Angles(0, math.pi, 0)), "Glow")
	for i = 0, BAYS - 1 do
		S.run[i] = Sets.Parts(w.Prop("HallBay", CF(0, 0, bayZ(i))), "TintRun")
	end
	local temple = CF(ROUND) * CFrame.Angles(0, math.pi / 10, 0) -- a gap of its ring of columns faces the hall
	S.ring = Sets.Parts(w.Prop("HallRotunda", temple), "GlowRing")
	S.door = {} -- the two he flies in between
	for i = 1, 10 do
		local a = math.rad(18 + 36 * i)
		local at = temple * CF(118 * math.cos(a), 0, 118 * math.sin(a)) * CFrame.Angles(0, -a, 0)
		local m = w.Prop("HallColumn", at)
		if at.Z > ROUND.Z + 100 then
			table.insert(S.door, m)
		end
	end
	-- outside, between the columns: the clouds close under the floor, and the floating temples of this sky. Two tiles of sea fill a
	-- picture: one pair lies under the first shots, one round the temple
	S.before, S.beyond = w.Sea(SEA, 6.8, WHITE, 2, V(0, 0, -520), 1), w.Sea(SEA, 6.8, WHITE, 2, V(0, 0, -1620), 1)
	S.clouds = table.move(S.beyond, 1, 2, 3, table.clone(S.before))
	w.Prop("FarTemple", CF(-620, 160, -600) * CFrame.Angles(0, 1, 0))
	w.Prop("FarTemple", CF(620, 230, -400) * CFrame.Angles(0, -1.1, 0))
	local function round(az, r, y) -- degrees to the right of the last statue, studs from where he stands before it
		return CF(math.sin(math.rad(az)) * r, y, -716 - math.cos(math.rad(az)) * r) * CFrame.Angles(0, -math.rad(az), 0)
	end
	S.peak = { w.Prop("FarPeak", round(-26, 1100, SEA + 58)), w.Prop("FarWings", round(27, 1300, SEA + 62)) }
	for i, c in { { -44, 620, 40, 1.6 }, { 40, 700, 70, 1.5 } } do
		S.peak[i + 2] = w.Cloud("Bank", round(c[1], c[2], c[3]), c[4])
		table.insert(S.clouds, S.peak[i + 2])
	end
	w.Drift({ S.peak[3], S.peak[4] }, 0.4)
	S.rays = {} -- the sun falls in between the columns, and at the end on the last statue
	for i, c in { { -300, 218, -110, 50, 0, -140, 34 }, { -300, 218, -278, 50, 0, -308, 34 }, { -300, 218, -446, 50, 0, -476, 34 }, { -300, 218, -614, 50, 0, -644, 34 }, { -260, 470, -1040, 6, 20, -836, 40 }, { -90, 520, -1080, 40, 20, -840, 56 } } do
		S.rays[i] = w.Flow({ From = V(c[1], c[2], c[3]), To = V(c[4], c[5], c[6]), W0 = c[7], W1 = 2.4 * c[7], Tex = TX.godray or TX.beamSoft, Tile = 500, Speed = 0.02 + 0.01 * (i % 3), Alpha = 0.7, Fade = 1 })
	end
	S.mist = w.Band({ At = V(0, 0, -380), R = 1000, H = 420, Tex = TX.beamSoft, Speed = 32, Glow = 0.2 }) -- where the sea of clouds ends in the sky
	S.curtain = w.Band({ At = V(0, 330, -380), R = 1080, H = 640, Tex = Sets.CURTAIN, Speed = 24, Glow = 1 })
	S.light, S.gilt = w.Light(60), w.Light(60) -- the one that climbs the last statue, and its gold on his face
	S.plinth = {}
	for i = 1, BAYS do
		local m = w.Prop("HallPlinth", CF(0, 0, 0))
		S.plinth[i] = { m = m, trim = Sets.Parts(m, "GlowTrim"), lamp = w.Light(60) }
	end
	return S
end

-- the section's pets, the commonest first; its Secret only when he has it
local function pets(zoneId)
	local list, have = {}, State.Profile and State.Profile.UnlockedIndexIds
	for _, d in PetsConfig.List do
		if d.Section == zoneId and (PetsConfig.NeededForIndexClear(d) or (type(have) == "table" and have[d.Id] == true)) then
			table.insert(list, d)
		end
	end
	table.sort(list, function(a, b)
		local ta, tb = (PetsConfig.Rarities[a.Rarity] or { Tier = 0 }).Tier, (PetsConfig.Rarities[b.Rarity] or { Tier = 0 }).Tier
		return if ta == tb then a.Id < b.Id else ta < tb
	end)
	return list
end

-- himself in stone: his parts as they stand now, without skin and clothes, the right arm raised to the sky
local function giant(w)
	local me, k = w.Me, nil
	local from = me.Root.CFrame * CF(0, -me.StandY, 0)
	local top = me.StandY + 1
	local parts = {}
	for _, d in me.Model:GetDescendants() do
		if d:IsA("BasePart") and d ~= me.Root and d.Transparency < 1 then
			local rel = from:ToObjectSpace(d.CFrame)
			table.insert(parts, { d = d, rel = rel })
			if d == me.Head then
				top = rel.Position.Y + d.Size.Y / 2
			end
		end
	end
	k = TALL / math.max(top, 3)
	local joint = me.Model:FindFirstChild("RightShoulder", true) or me.Model:FindFirstChild("Right Shoulder", true)
	local raise = nil
	if joint and joint.Part0 then
		local at = CF(from:PointToObjectSpace((joint.Part0.CFrame * joint.C0).Position))
		raise = at * CFrame.Angles(0, 0, math.rad(-14)) * CFrame.Angles(math.rad(168), 0, 0) * at:Inverse()
	end
	local base = w.Space * CF(ROUND + V(0, 18, 0)) * CFrame.Angles(0, math.pi, 0) -- it looks down the hall at him
	local g = { list = {}, base = base, k = k }
	for _, e in parts do
		local d, rel = e.d, e.rel
		if raise and (d.Name == "RightUpperArm" or d.Name == "RightLowerArm" or d.Name == "RightHand" or d.Name == "Right Arm") then
			rel = raise * rel
			if d.Name ~= "RightUpperArm" and d.Name ~= "RightLowerArm" then
				g.hand = base * (rel.Position * k)
			end
		end
		local p = d:Clone()
		for _, x in p:GetChildren() do
			if x:IsA("SpecialMesh") then
				x.TextureId, x.VertexColor = "", V(1, 1, 1)
				if x.MeshType == Enum.MeshType.FileMesh then
					x.Scale *= k
					x.Offset *= k
				end
			elseif not x:IsA("DataModelMesh") then
				x:Destroy()
			end
		end
		if p:IsA("MeshPart") then
			p.TextureID = ""
		end
		p.Name = "Giant"
		p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
		p.Material, p.Color, p.Reflectance = Enum.Material.Marble, ASLEEP, 0
		p.Size = d.Size * k
		p.CFrame = base * (rel.Rotation + rel.Position * k)
		p.Parent = w.Folder
		table.insert(g.list, { p = p, y = rel.Position.Y * k })
	end
	local tier = math.clamp(tonumber(State.Profile and State.Profile.EquippedWingTier) or 1, 1, 12)
	g.wings = Sets.Wings(tier, w.Folder)
	g.gilt = {}
	for _, e in g.wings.all do
		if e.p:IsA("MeshPart") then
			e.p.TextureID = "" -- the stud tile would hide the stone's and the gold's colour, and so would the colours painted on the wings
			local s = Sets.Stone(ASLEEP)
			if s then
				s.Parent = e.p
				table.insert(g.gilt, { s = s, glow = e.glow })
			end
		end
	end
	g.ws = math.min(196 / g.wings.Span, k * 1.1)
	local torso = from:ToObjectSpace(me.Torso.CFrame)
	g.back = base * CF(torso.Position * k) * CF(0, 0.45 * k, 0.62 * k)
	return g
end

-- the section's name and what was won, each on a beat of its own; at = another place for them (the form without a camera)
function Hall.Words(st, at)
	local d = st.data
	local zone, money = ZonesConfig.Get(d.ZoneId or 1), d.Stardust or 0
	local won = { { Text = if d.Reward == "Pedestal" then "+1 PEN SPACE" else string.format("+%d%% SPEED", EventsConfig.IndexReward.SpeedPct), Paint = "white", After = 0.55 } }
	if money > 0 then
		table.insert(won, { Text = "+$" .. UITheme.fmtShort(money), Paint = "cash", After = 1.15 })
	end
	st.cine.Title({ Line1 = string.upper((zone and zone.Name or "SECTION") .. " COMPLETE!"), Paint = Sets.Vivid(zone and zone.Colors.Accent or GOLD, 0.45, 1), At = at, Size = UDim2.fromScale(0.9, 0.26), Beats = won })
end

function Hall.Film(w)
	local S, me, FX, st, d = w.Set, w.Me, w.FX, w.St, w.Data
	local zone = ZonesConfig.Get(d.ZoneId or 1)
	local accent = Sets.Vivid(zone and zone.Colors.Accent or GOLD, 0.45, 1)
	w.accent, w.flash = accent, 0
	w.out, w.into = Sets.Curve(OUT), Sets.Curve(IN)
	local list = pets(d.ZoneId or 1)
	while #list > BAYS do
		table.remove(list, 1)
	end
	-- the scene second he reaches a depth of the hall
	local function when(z)
		for t = K.gate, K.land, 0.02 do
			if w.into(1 - (1 - span(t, K.gate, K.land)) ^ 1.16).Z <= z then
				return t
			end
		end
		return K.land
	end
	w.statues = {}
	local skip = BAYS - #list
	for i = 1, BAYS do
		local b, def = S.plinth[i], list[i - skip]
		b.m.Parent = if def then w.Folder else nil
		if def then
			local side = if i % 2 == 0 then 1 else -1
			local z = bayZ(i - 1)
			b.m:PivotTo(w.Space * CF(side * ASIDE, 36, z) * CFrame.Angles(0, math.pi, 0))
			local m = st.pvc.BuildPetModel(def.Id, 1, "None", true)
			local box, ext = m:GetBoundingBox()
			local foot = box.Position.Y - ext.Y / 2
			local k = math.min(96 / ext.Y, 84 / ext.X, 104 / ext.Z)
			m:ScaleTo(m:GetScale() * k)
			local s = { m = m, side = side, z = z, i = i, pose = -1, tall = ext.Y * k, deep = ext.Z * k, cf = w.Space * CF(side * ASIDE, 36, z), at = when(z + 74), u = -1, trim = b.trim, lamp = b.lamp, def = def, parts = {}, color = Sets.RarityColor(def.Rarity) }
			for _, p in m:GetDescendants() do
				if p:IsA("BasePart") then
					p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
					local tile, stone = if p:IsA("MeshPart") and p.TextureID ~= "" then p.TextureID else nil, nil
					-- asleep it has one colour only, so the stone is cut in shades: dark feet, a light head, the face carved deep
					-- into it, and its lids down to a dark line
					local lid, cold = p:GetAttribute("Kind") == "lid", NIGHT:Lerp(ASLEEP, 0.4 + 0.6 * math.clamp((p.Position.Y - foot) / (0.66 * ext.Y), 0, 1))
					if lid then
						p.Transparency, p.CFrame, p.Size = 0, p.CFrame * CF(0, 0.11 * p.Size.Y, 0), p.Size * V(1, 0.78, 1)
						cold = NIGHT:Lerp(ASLEEP, 0.82)
					elseif string.find(p.Name, "Face") then
						cold = NIGHT:Lerp(ASLEEP, 0.16)
					end
					cold = cold:Lerp(Color3.new(0, 0, 0), 0.36) -- its lamp burns for the pet, not for the stone
					if tile then
						p.TextureID = "" -- it hides a part's colour: asleep, it has to be stone
					end
					if p:IsA("MeshPart") then
						stone = Sets.Stone(cold)
						if stone then
							stone.Parent = p
						end
					end
					-- what glows on a pet is a lamp as big as a door on a giant: its glow is turned down
					table.insert(s.parts, { p = p, c = if p.Material == Enum.Material.Neon then p.Color:Lerp(NIGHT, 0.4) else p.Color, m = p.Material, tile = tile, stone = stone, lid = lid, cold = cold, eyes = tile ~= nil and string.find(p.Name, "Face") ~= nil })
				elseif p:IsA("ParticleEmitter") or p:IsA("Trail") or p:IsA("Beam") or p:IsA("Light") then
					p:Destroy()
				end
			end
			m:PivotTo(s.cf * CFrame.Angles(0, math.pi - side * 0.42, 0))
			s.lamp.Parent.Position, s.lamp.Color = s.cf.Position + V(-side * 26, 0.64 * s.tall, 0.5 * s.deep + 26), DAY:Lerp(s.color, 0.12)
			-- where its eyes are and how big its head is: the close shot needs both, and no two pets have them in the same place
			local l, r, head = m:FindFirstChild("LidL", true), m:FindFirstChild("LidR", true), m:FindFirstChild("Head", true)
			s.eyes = if l and r then w.Space:PointToObjectSpace((l.Position + r.Position) / 2) else V(side * (ASIDE - 6), 36 + 0.62 * s.tall, z + 0.3 * s.deep)
			s.head = math.clamp(if head and head:IsA("BasePart") then head.Size.Y else 0.5 * s.tall, 0.3 * s.tall, 0.7 * s.tall)
			m.Parent = w.Folder
			table.insert(w.statues, s)
		end
	end
	w.giant = giant(w)
	w.day, w.sky = 0, -1

	local cues, shots = {}, {}
	local function shot(o)
		table.insert(shots, o)
	end
	local function cue(t, o)
		o.At = t
		table.insert(cues, o)
	end
	local function sound(t, key, opts)
		cue(t, { Sfx = key, Opts = opts })
	end
	local function at()
		return me.Root.Position
	end
	-- the light of the hall: night, a step brighter with every statue, then the gold of the temple
	-- up = while they wake: the shade is lifted, or a pet in its own colours is dark red and black
	local function light(k, up)
		local far, open = if up then Color3.fromRGB(184, 172, 168) else Color3.fromRGB(120, 110, 124), if up then Color3.fromRGB(202, 190, 184) else Color3.fromRGB(148, 138, 146)
		local shade = if up then 0.4 + 0.8 * k else k
		return { ClockTime = 17.4 - 1.4 * k, Brightness = 1.2 + 0.55 * k, ExposureCompensation = -0.1 - 0.04 * k, FogEnd = 9000, Ambient = Color3.fromRGB(82, 80, 108):Lerp(far, shade), OutdoorAmbient = Color3.fromRGB(100, 98, 128):Lerp(open, shade),
			AtmosphereDensity = 0.24, AtmosphereColor = Color3.fromRGB(120, 124, 180):Lerp(Color3.fromRGB(255, 236, 206), k), AtmosphereDecay = Color3.fromRGB(50, 48, 92):Lerp(Color3.fromRGB(220, 176, 140), k) }
	end

	sound(0, "BedTemple")
	sound(0, "CueWonder", { Land = K.open })
	sound(0.15, "WhooshBy", { Land = 0.45 })
	sound(0.5, "WhooshBig", { Volume = 0.6 })
	cue(0.75, { Sfx = "BellToll", Do = function()
		w.gateLit = true
		FX.Burst("HallSun", function()
			return FXKit.layers(Sets.Core(90), R.twinkles(20), R.stars(16, 70))
		end, w.P(0, 270, 30), accent, 1)
	end })
	sound(K.gate - 0.1, "WhooshFast")
	for n, s in w.statues do
		cue(s.at, { Sfx = "RevealPop", Opts = { Pitch = 0.75 + 0.07 * n, Volume = 0.6 }, Shake = { 0.6 + 0.05 * n, 0.3 }, Do = function()
			local mid = s.cf.Position + V(0, s.tall * 0.5, 0)
			-- before its chest: the light hides how the stone turns into fur
			FX.Burst("HallWake", function()
				return FXKit.layers(Sets.Core(80), R.twinkles(16), R.embers(26, 80))
			end, (s.cf * CF(-0.1 * s.side * s.deep, 0.42 * s.tall, 0.5 * s.deep + 6)).Position, s.color, 1)
			-- the stone breaks off it
			FX.Chunks({ At = mid, N = 22, R = s.tall * 0.42, Dir = V(-s.side * 0.5, 0.25, 0.7), Spread = 1.1, Speed = 74, Size = { 3, 9 }, Life = 1.5, G = 74, Colors = { STONE, ASLEEP, Color3.fromRGB(206, 208, 226) } })
			w.flash = 0.7
			Sets.Look({ Light = light(n / #w.statues * 0.7, true) }, 0.25)
		end })
		sound(s.at, "HitGlass", { Volume = 0.3, Pitch = 0.8 + 0.05 * n })
		sound(s.at + 0.02, "RockDebris", { Volume = 0.35 })
		cue(s.at + 0.3, { Sfx = "HitBoom", Opts = { Volume = 0.3, Pitch = 1.1 }, Do = function()
			local p = w.Space * V(s.side * ASIDE, 36, s.z)
			FX.Dust({ At = p, N = 10, R = 26, Out = 44, S0 = 6, S1 = 20, Life = 1.1, Color = WHITE:Lerp(accent, 0.15), Alpha = 0.5 })
		end })
	end
	sound(K.land - 0.2, "Hush", { For = 0.22, To = 0.25 })
	cue(K.land, { Sfx = "LandingBoom", Shake = { 0.9, 0.35 }, Do = function()
		local p = w.Space * LAND
		FX.Ring({ At = p, R0 = 2, R1 = 44, Sec = 0.6, H = 8, Color = accent })
		FX.Dust({ At = p, N = 16, R = 2, Out = 26, S0 = 2, S1 = 6, Life = 1.1, Color = WHITE:Lerp(accent, 0.15), Alpha = 0.5, Clear = V(0, 0, -1) })
		FX.Chunks({ At = p, N = 14, R = 2.6, Dir = V(0, 0.7, 1), Spread = 0.8, Speed = 34, Size = { 0.25, 0.7 }, Life = 1, Near = 14, Colors = { STONE, ASLEEP, GOLD } })
	end })
	cue(K.hush, { Sfx = "Hush", Opts = { For = K.rise - K.hush, To = 0.04 }, Do = function()
		local dusk = light(0.3)
		dusk.ClockTime = nil -- the shadows stay where they are
		Sets.Look({ Light = dusk }, 0.4)
	end })
	sound(K.rise, "RiserShort", { Land = K.open - K.rise })
	sound(K.rise, "SparkleRise")
	sound(K.rise + 0.05, "StoneRise", { Volume = 0.6 })
	cue(K.rise, { Do = function()
		Sets.Look({ Light = light(1) }, 0.9)
		FX.Stream({ From = function()
			return w.Space * (ROUND + V(0, 20, 0))
		end, To = function()
			return w.Space * (ROUND + V(0, 18 + TALL, 0))
		end, N = 34, Sec = 0.6, Over = 0.5, Arc = 34, R = 52, Size = { 1, 3 }, Colors = { GOLD, WHITE, accent }, Glow = true })
	end })
	cue(K.open, { Sfx = "HitBoom", Shake = { 1.7, 0.7 }, Do = function()
		local p = w.giant.back.Position
		w.Flash(GOLD, 0.28)
		FX.Burst("HallOpen", function()
			return FXKit.layers(Sets.Core(90), R.embers(44, 120), R.twinkles(26))
		end, p + V(0, 10, 30), GOLD, 1)
		FX.Ring({ At = w.Space * (ROUND + V(0, 18, 0)), R0 = 40, R1 = 150, Sec = 1, H = 26, Color = GOLD })
		FX.Chunks({ At = p, N = 36, R = 40, Dir = V(0, 0.5, 1), Spread = 1.2, Speed = 90, Size = { 2, 6 }, Life = 1.9, G = 60, Colors = { STONE, ASLEEP, GOLD } })
		w.flash = 1
	end })
	sound(K.open, "WingUnfurl")
	sound(K.open, "ChoirHit")
	sound(K.snap, "WingFlapBig")
	sound(K.face + 0.1, "BreathIn")
	cue(K.hero, { Keep = true, Do = function()
		Hall.Words(st)
		Sets.Look({ Light = light(1) }, 0.2)
	end })
	sound(K.hero, "Fanfare")
	cue(K.hero + 0.1, { Do = function()
		me:Flap(1.4)
		FX.Burst("HallCheer", function()
			return FXKit.layers(R.confetti(36, accent, GOLD, 46), R.twinkles(12))
		end, w.Space * (ROUND + V(0, 66, 60)), accent, 1)
	end })
	cue(K.hero + 0.5, { Do = function()
		me:Mode("hover")
	end })

	-- 0..1: how far he has gone up at the end
	local function rise(t)
		return 1 - (1 - span(t, K.hero, K.hero + 1.2)) ^ 3
	end
	w.rise = rise
	local function chase(back, up, ahead)
		return function()
			local u = 1 - (1 - span(w.Film.T, K.gate, K.land)) ^ 1.16
			return w.Space * (w.into(math.max(u - back, 0)) + V(0, up, if u < back then 26 * (1 - u / back) else 0))
		end, function()
			local u = 1 - (1 - span(w.Film.T, K.gate, K.land)) ^ 1.16
			return w.Space * (w.into(math.min(u + ahead, 1)) + V(0, 9, -10))
		end
	end
	local by = {}
	for _, s in w.statues do
		by[s.i] = s
	end
	local third, fourth = by[4], by[5]
	-- 1: the gate; he comes in over the lens
	shot({ At = 0, Cam = { V(58, 26, 452), V(34, 18, 372) }, Look = { V(0, 120, 0), V(0, 132, 0) }, Mm = { 20, 23 }, Hand = 0.2, Grade = { Tint = Color3.fromRGB(222, 224, 255), Contrast = 0.12, Saturation = 0, In = 0.1 } })
	-- 2: down the hall behind him
	local c1, l1 = chase(0.034, 5, 0.06)
	shot({ At = K.gate, Cam = c1, Look = l1, Mm = 21, Hand = 0.35, Ease = "Linear" })
	-- 3: from the floor between two plinths, he crosses in front of the waking giant
	sound(third.at + 0.2, "WhooshBy", { Land = 0.25 })
	shot({ At = third.at - 0.5, Cam = { V(-third.side * 98, 5, third.z + 5), V(-third.side * 84, 9, third.z + 1) }, Look = { V(0, 54, third.z + 24), V(third.side * 44, 74, third.z) }, Mm = { 21, 25 }, Hand = 0.5 })
	-- 4: stone turns to skin, close; he shoots past the lens
	w.past = fourth.at - 0.12
	shot({ At = w.past, Cam = { fourth.eyes + V(-fourth.side * 0.46, 0.16, 0.9) * (1.75 * fourth.head), fourth.eyes + V(-fourth.side * 0.38, 0.1, 0.92) * (1.35 * fourth.head) }, Look = fourth.eyes - V(0, 0.1 * fourth.head, 0), Mm = { 30, 34 }, Hand = 0.4 })
	-- 5: the last three, faster and leaning
	local c2, l2 = chase(0.024, 3.4, 0.05)
	shot({ At = fourth.at + 0.95, Cam = c2, Look = l2, Mm = { 20, 18 }, Roll = { -9, 9 }, Hand = 0.6, Ease = "InOut" })
	-- 6: he lands; behind him the hall is alive
	shot({ At = K.land - 0.6, Cam = { V(-4.7, 1.5, LAND.Z - 8), V(-3.9, 1.8, LAND.Z - 7.6) }, Look = function()
		return at() + V(0, 0.3, 0)
	end, Mm = 20, Hand = 0.45 })
	-- 7: a held breath before the dark one
	shot({ At = K.hush, Cam = { V(7, 2.2, LAND.Z + 19), V(4.5, 2, LAND.Z + 15) }, Look = { V(0, 24, ROUND.Z), V(0, 62, ROUND.Z) }, Mm = { 22, 20 }, Hand = 0.2, Ease = "InOut", Grade = { Tint = Color3.fromRGB(206, 210, 255), Contrast = 0.14, Saturation = -0.08, In = 0.3 } })
	-- 8: the light climbs it, the wings open
	shot({ At = K.rise + 0.02, Cam = { V(-34, 20, ROUND.Z + 88), V(0, 58, ROUND.Z + 120) }, Look = { V(0, 56, ROUND.Z), V(0, 90, ROUND.Z) }, Mm = { 24, 18 }, Hand = 0.15, Ease = "Out", Grade = { Tint = Color3.fromRGB(255, 242, 216), Contrast = 0.12, Saturation = 0.12, In = 0.8 } })
	shot({ At = K.face, Cam = { V(2.6, 4.7, LAND.Z - 5.4), V(1.8, 4.5, LAND.Z - 4.6) }, Look = function()
		return me.Head.Position
	end, Mm = { 48, 58 }, Hand = 0.35, Soft = 0.2 })
	-- 10: he goes up with one stroke of his wings and hangs before himself in gold, as it stands; the words have the sky over the crown
	local function up(t) -- a still view (Reduced Motion) hangs up there from the start: from below he would rise out of it
		return if w.Calm then 1 else rise(t)
	end
	shot({ At = K.hero, Cam = function()
		local u = up(w.Film.T)
		return w.Space * V(4 - 2 * u, 5 + 32 * u, -716 + 3 * span(w.Film.T, K.hero, K.Length)) -- past the last columns: before them two plain ones stood in a third of the picture
	end, Look = function()
		return w.Space * V(0, 44 + 55 * up(w.Film.T), ROUND.Z)
	end, Mm = { 19, 17 }, Hand = 0.12, Ease = "Out", Grade = { Tint = Color3.fromRGB(255, 246, 226), Contrast = 0.06, Saturation = 0.12, In = 0.4 } })

	for i, s in shots do
		s.Pace = PACE[i]
	end

	return {
		Length = K.Length, Settle = K.hero + 0.6, Shots = shots, Cues = cues,
		Track = { { 0, "flight", 0.01 }, { K.land - 0.16, "brace", 0.12 }, { K.land - 0.02, "filmLand", 0.06 }, { K.land + 0.35, "stand", 0.35 }, { K.rise + 0.1, "gasp", 0.4 }, { K.open + 0.02, "shield", 0.1 }, { K.snap + 0.1, "stand", 0.25 }, { K.hero + 0.1, "heroRise", 0.35 } }, -- as his statue stands
		Slow = { { At = K.open + 0.1, Speed = 0.2, For = 1.0, In = 0.06, Out = 0.12 } },
		Look = { Sky = d.ZoneId or 1, Turn = 0, Haze = NIGHT:Lerp(WHITE, 0.45), Cloud = WHITE:Lerp(accent, 0.18), Light = light(0) },
		Start = function()
			w.gateLit = false
			FX.Air({ tex = TX.feather or TX.twinkle, Box = V(110, 70, 110), rate = 14, life = NumberRange.new(3, 5), size = FXKit.seq({ 0.7, 1, 0.8 }, 0.3), alpha = FXKit.fade(0.1, 0.15, 0.6), speed = NumberRange.new(1, 5), accel = V(0, -1.4, 0), light = 0.5,
				spin = NumberRange.new(-60, 60), spread = Vector2.new(180, 180), color = ColorSequence.new(WHITE:Lerp(accent, 0.25)) })
			me:Mode("fly")
		end,
	}
end

function Hall.Step(w, film, dt)
	local T, S, me = film.T, w.Set, w.Me
	w.flash = math.max(0, w.flash - dt * 2.6)
	Sets.Paint(S.sun, NIGHT:Lerp(w.accent, if w.gateLit or T > K.gate then 1 else 0):Lerp(WHITE, 0.25 + 0.4 * w.flash))
	-- the hall goes dark before the last one
	local dim = 1 - 0.9 * smooth(span(T, K.hush, K.hush + 0.4))
	for _, s in w.statues do
		local u = span(T, s.at, s.at + 0.3)
		if (u > 0) ~= s.awake then -- its stone breaks. In one step: the engine takes some frames to dress a mesh again, and a change in steps shows halves
			s.awake = u > 0
			for _, e in s.parts do
				local p = e.p
				p.Color, p.Material = if s.awake and not e.eyes then e.c else e.cold, if s.awake then e.m else Enum.Material.Marble
				if e.lid then -- it opens its eyes
					p.Transparency = if s.awake then 1 else 0
				end
				if e.tile then
					p.TextureID = if s.awake then e.tile else ""
				end
				if e.stone then
					e.stone.Parent = if s.awake then nil else p
				end
			end
		end
		if s.awake and not s.sees and T > s.at + 0.5 then -- until their picture is there its eyes stay dark: bare they were two bright discs
			s.sees = true
			for _, e in s.parts do
				if e.eyes then
					e.p.Color = e.c
				end
			end
		end
		if u ~= s.shone or dim ~= w.dim then
			s.shone = u
			Sets.Paint(s.trim, NIGHT:Lerp(s.color:Lerp(WHITE, 0.22):Lerp(NIGHT, 0.46), u * dim))
			Sets.Paint(S.run[s.i - 1], NIGHT:Lerp(w.accent:Lerp(NIGHT, 0.4), u * dim))
			s.lamp.Brightness = 2.9 * dim -- the same asleep and awake: a phone takes a changed lamp over piece by piece, with hard edges across the face
		end
		local v = smooth(span(T, s.at + 0.75, s.at + 1.45)) -- it turns to look after him
		local pose = u + v
		if pose ~= s.pose then
			s.pose = pose
			s.m:PivotTo(s.cf * CF(0, 11 * math.sin(math.pi * u) + 7 * math.abs(math.sin(math.pi * 2 * v)), 0) * CFrame.Angles(0, math.pi - s.side * (0.42 + 2.42 * v), 0))
		end
		local near = math.abs(workspace.CurrentCamera.CFrame.Position.Z - s.cf.Position.Z) < 330 and not (T >= K.hero and s.i == BAYS)
		if s.near ~= near then
			s.near = near
			s.m.Parent, s.lamp.Enabled = if near then w.Folder else nil, near
			if s.i == BAYS then -- it would stand before the lens of the last picture
				S.plinth[BAYS].m.Parent = s.m.Parent
			end
		end
	end
	w.dim = dim
	local away = T >= K.land - 0.6
	w.Show(S.before, T < w.past)
	w.Show(S.beyond, T >= w.past)
	w.Show(S.peak, away) -- between the columns of the hall only the near ones are seen
	if away ~= S.away then -- from the landing on the pictures are taken from between them, and they would stand in a third of each
		S.away = away
		for _, m in S.door do
			m.Parent = if away then nil else w.Folder
		end
	end
	-- the sky wakes with the hall: the clouds lose the night statue by statue, and a curtain of light rises with the last one
	local lights = 0
	for _, s in w.statues do
		lights += if T >= s.at then 1 else 0
	end
	w.day += ((if T >= K.open then 1 else 0.65 * lights / #w.statues) - w.day) * math.min(1, 3 * dt)
	local sky = math.floor(w.day * 24 + 0.5) / 24
	if sky ~= w.sky then
		w.sky = sky
		local c = NIGHT:Lerp(WHITE, 0.8):Lerp(w.accent, 0.1):Lerp(DAY, sky)
		Sets.Paint(S.clouds, c)
		S.mist.Set(c:Lerp(WHITE, 0.3), 0.85)
		S.curtain.Set(w.accent:Lerp(GOLD, 0.45), 0.6 * smooth((sky - 0.65) / 0.35))
	end
	-- the giant: the light climbs it, then its wings open
	local g = w.giant
	local front = -14 + (TALL + 70) * span(T, K.rise, K.open)
	if front ~= g.front then
		g.front = front
		for _, e in g.list do
			local u = smooth((front - e.y) / 14)
			if u ~= e.u then
				e.u = u
				e.p.Color = ASLEEP:Lerp(GOLD, u):Lerp(WHITE, 0.4 * math.sin(math.pi * u))
				e.p.Material = if u > 0.5 then Enum.Material.SmoothPlastic else Enum.Material.Marble
				e.p.Reflectance = 0.16 * u -- without the sky in it the gold reads as brown paint
			end
		end
		Sets.Paint(S.ring, NIGHT:Lerp(GOLD, smooth((front + 14) / 20)))
	end
	local lit = smooth((front - TALL * 0.7) / 40)
	if lit ~= g.lit then
		g.lit = lit
		for _, e in g.wings.all do
			e.p.Color = ASLEEP:Lerp(if e.glow then GOLD:Lerp(WHITE, 0.35) else GOLD, lit)
			e.p.Material = if lit > 0.5 then Enum.Material.SmoothPlastic else Enum.Material.Marble
			e.p.Reflectance = 0.16 * lit
		end
		for _, e in g.gilt do
			e.s.Color = ASLEEP:Lerp(if e.glow then GILT:Lerp(WHITE, 0.4) else GILT, lit)
		end
	end
	local o = smooth(span(T, K.open, K.snap))
	local settle = math.sin(math.pi * span(T, K.snap, K.snap + 0.5)) * 7
	if o ~= g.o or settle ~= g.settle then
		g.o, g.settle = o, settle
		g.wings:Pose(g.back, 26 * o - settle, 74 * (1 - o) - 8 * o, 16 * o - settle * 1.4, 80 * (1 - o) - 12 * o, g.ws)
	end
	S.light.Color = Sets.Warm(WHITE:Lerp(w.accent, 0.3)):Lerp(GOLD, span(T, K.rise, K.open))
	if T < K.rise then
		S.light.Brightness, S.light.Parent.Position = 0.35 + 0.5 * w.flash, me.Root.Position + V(0, 9, -7)
	else -- it climbs the last statue
		S.light.Brightness, S.light.Parent.Position = 1.3 + 1.1 * w.flash, w.Space * (ROUND + V(0, 18 + math.clamp(front, 10, TALL * 0.8), 50))
	end
	S.gilt.Color, S.gilt.Brightness = if T < K.hero then GOLD else DAY, 0.95 * span(T, K.open, K.snap)
	S.gilt.Parent.Position = if T < K.hero then w.Space * (LAND + V(2, 7, -10)) else me.Feet * V(5, 7, -11)

	-- him
	if T < K.land then
		local p, dir
		if T < K.gate then
			p, dir = w.out((T / K.gate) ^ 0.9)
		else
			p, dir = w.into(1 - (1 - span(T, K.gate, K.land)) ^ 1.16)
		end
		local flat = smooth(span(T, K.land - 0.42, K.land - 0.04))
		me.Flying = flat < 0.6
		me.Grounded = false
		me.Roll = -dir.X * 1.9 * (1 - flat)
		me:FlyAt(w.Space * p, dir:Lerp(V(0, 0, -1), flat).Unit, me.Roll, 60 * (1 - flat))
	else
		me.Flying, me.Grounded, me.Roll = false, T < K.hero, 0
		me.Feet = w.Space * (if T < K.hero then CF(LAND) else CF(-7, 3 + 34.2 * w.rise(T) + 0.5 * math.sin(T * 2.6), -730) * CFrame.Angles(0, math.pi + 0.3, 0))
	end
	NOD.Neck = V(0.1 * math.sin((T - K.face) * 5), 0.14 * math.sin((T - K.face) * 3.2), 0)
	me.Extra = if T >= K.face and T < K.hero then NOD else nil -- he takes it in from crown to feet
	me.Look = if T > K.land + 0.3 and T < K.hero then g.back.Position + V(0, 20 * smooth(span(T, K.rise, K.open)), 0) else nil
	if T >= K.land - 0.4 and T < K.land + 0.3 then
		me:Mode("flare")
	elseif T >= K.land + 0.3 and T < K.open then
		me:Mode("idle")
	elseif T >= K.open and T < K.hero then
		me:Mode("shake")
	end
end

function Hall.Clean(w)
	for _, s in w.statues do
		s.m:Destroy()
	end
	for _, e in w.giant.list do
		e.p:Destroy()
	end
	w.giant.wings.Model:Destroy()
end

return Hall
