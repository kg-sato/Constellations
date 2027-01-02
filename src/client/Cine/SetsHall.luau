--!nocheck
-- Cine/SetsHall (2026-12-21, docs/FILM_PLAN.md row 5): a finished index page. He flies through a gate 300 studs tall into the Hall
-- of Wings, 670 studs of colonnade where that section's pets stand as stone giants. Each one bursts out of its stone as he
-- passes it, and turns to look after him. At the end, in the round temple, the last statue is still dark: himself, his own wings folded. The light climbs it
-- from the feet to the crown, the wings open, and the reward is his. He stands as it stood, arms and wings wide, and the lens leaves
-- him, up over its shoulder to beside its golden head: from there he is tiny, the lights of the hall go on away from him, bay by bay,
-- and the giant nods to him.
-- The statues are the pets of the page he has filled (pets(), by PetsConfig.List), so the film of every section is another one. It is the
-- only film of an index page (owner, 2026-12-27: "just have the main one and nothing else").
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Config = ReplicatedStorage:WaitForChild("Config")
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local ZonesConfig = require(Config:WaitForChild("ZonesConfig"))
local EventsConfig = require(Config:WaitForChild("EventsConfig"))
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))
local FXKit = require(script.Parent.Parent:WaitForChild("Flight"):WaitForChild("FXKit"))
local BodyPose = require(script.Parent.Parent:WaitForChild("Flight"):WaitForChild("BodyPose"))
local State = require(script.Parent.Parent:WaitForChild("ClientState"))
local Sets = require(script.Parent:WaitForChild("Sets"))

local Hall = { Slot = "Hall" }

local R, TX = FXKit.recipe, FXKit.T
local V, CF = Vector3.new, CFrame.new
local smooth, span = Sets.Smooth, Sets.Span
local WHITE, GOLD, GILT = Color3.new(1, 1, 1), Color3.fromRGB(244, 170, 44), Color3.fromRGB(255, 190, 72) -- GILT = the wings' gold, which mirrors nothing
local MARBLE, BRONZE = Color3.fromRGB(206, 204, 220), Color3.fromRGB(196, 118, 24)
local STONE, NIGHT, ASLEEP = Color3.fromRGB(120, 124, 156), Color3.fromRGB(66, 74, 134), Color3.fromRGB(184, 186, 212) -- they sleep as marble, a shade under the hall's own
local BAY, FIRST, BAYS = 84, -78, 8
local ROUND, LAND = V(0, -0.35, -840), V(0, -0.35, -738) -- the temple's middle, and where he lands before its steps
local ALONE = V(0, -0.35, -630) -- where he stands in the last picture, among the first giants and clear of the words
-- the lens from there past the statue's front to beside its head, before every pair of wings; x = how far out its hair lets it stand
local function crane(x)
	return { V(3, 4.2, ALONE.Z - 16), V(9, 28, ALONE.Z - 64), V(x, 84, -786), V(x + 7, 130, -828), V(x, 125, -848) }
end
local WAVE, STEP = 0.45, 0.17 -- when the first light goes on after he has thrown his arms open, and the seconds from bay to bay
local NOD = 1.3 -- and when the giant nods to him
local DAY = Color3.fromRGB(255, 246, 232)
local ASIDE = 72 -- the giants stand this far from the middle, inside the columns
local TALL = 108 -- studs from the giant's feet to the top of its head
-- his own poses, degrees: head back before the dark giant; the wind of its wings; "that is me?", a hand on his chest; and as it stands
local LOOKS_UP = { Root = V(5), Waist = V(4), Neck = V(6), LArm = V(-10, 0, -26), RArm = V(-10, 0, 26), LElbow = V(24), RElbow = V(24), LLeg = V(14, 0, -8), RLeg = V(-16, 0, 8), LKnee = V(-16), RKnee = V(-8) }
local BLOWN = { Root = V(-16), Waist = V(18), Neck = V(-12), LArm = V(-52, 0, -44), RArm = V(-52, 0, 44), LElbow = V(12), RElbow = V(12), LLeg = V(44, 0, -10), RLeg = V(-22, 0, 12), LKnee = V(-50), RKnee = V(-12) }
local THATS_ME = { Waist = V(2, 8), Neck = V(0, -2, 9), LArm = V(14, -40, 20), RArm = V(-6, 0, 14), LElbow = V(96), RElbow = V(16), LLeg = V(6, 0, -6), RLeg = V(-4, 0, 6), LKnee = V(-10), RKnee = V(-4) }
local LIKE_IT = { Waist = V(6), Neck = V(14), LArm = V(0, 0, -112), RArm = V(0, 0, 112), LLeg = V(0, 0, -9), RLeg = V(0, 0, 9) }
local JOINTS = { "Root", "Waist", "Neck", "LArm", "RArm", "LElbow", "RElbow", "LLeg", "RLeg", "LKnee", "RKnee" }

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
		S.plinth[i] = { m = m, trim = Sets.Parts(m, "GlowTrim"), wash = Sets.Parts(m, "TintWash"), lamp = w.Light(60) }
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

-- what is carved on the giant, in shares of the part it lies on (its front is -Z): the part, the middle, the size, its tone (1 = the body's own
-- gold, less = darker, more = paler), degrees it is turned about Z. Bare, the body was smooth slabs, the plainest thing in the hall
local CARVED = {}
do
	local function on(part, x, y, z, a, b, c, tone, turn)
		table.insert(CARVED, { Part = part, At = V(x, y, z), Size = V(a, b, c), Tone = tone, Turn = turn or 0 })
	end
	for _, body in { "UpperTorso", "Torso" } do
		on(body, 0, 0.16, -0.5, 0.3, 0.7, 0.08, 1.35) -- the shirt, the tie and its knot
		on(body, 0, 0.08, -0.54, 0.11, 0.62, 0.1, 0.55)
		on(body, 0, 0.42, -0.55, 0.15, 0.12, 0.12, 0.5)
		on(body, 0, -0.34, -0.52, 0.06, 0.06, 0.12, 0.5)
		for s = -1, 1, 2 do
			on(body, 0.2 * s, 0.2, -0.52, 0.16, 0.66, 0.12, 0.82, -14 * s) -- the lapels, the pockets, the seams of the shoulders
			on(body, 0.3 * s, -0.22, -0.5, 0.24, 0.07, 0.1, 0.78)
			on(body, 0.33 * s, 0.48, 0, 0.3, 0.07, 1.06, 0.82)
		end
		on(body, -0.31, 0.2, -0.5, 0.14, 0.1, 0.1, 1.35) -- the cloth in his breast pocket
	end
	on("LowerTorso", 0, 0.3, 0, 1.05, 0.34, 1.08, 0.55)
	on("LowerTorso", 0, 0.3, -0.56, 0.16, 0.4, 0.1, 1.35)
	for s = -1, 1, 2 do -- the tails of the jacket, open in the middle
		on("LowerTorso", 0.3 * s, -0.1, -0.5, 0.42, 0.7, 0.1, 0.84, -5 * s)
	end
	for _, s in { "Left", "Right" } do
		-- a crease down the trousers, folds at the knee, a hem. (Folds lie on the front only, sunk in: limbs grow narrow, and round them the bands stood in the air)
		on(s .. "UpperLeg", 0, 0, -0.48, 0.1, 1, 0.1, 1.25)
		on(s .. "UpperLeg", 0.16, -0.3, -0.45, 0.4, 0.07, 0.12, 0.78, 14)
		on(s .. "UpperLeg", -0.16, -0.4, -0.45, 0.4, 0.07, 0.12, 0.78, -12)
		on(s .. "LowerLeg", 0, 0.04, -0.48, 0.1, 0.8, 0.1, 1.25)
		on(s .. "LowerLeg", 0.15, 0.36, -0.45, 0.4, 0.07, 0.12, 0.78, -14)
		on(s .. "LowerLeg", 0, -0.42, 0, 1.12, 0.16, 1.14, 0.82)
		on(s .. "Foot", 0, -0.36, -0.08, 1.2, 0.34, 1.3, 0.5) -- shoes: a sole, a cap, laces
		on(s .. "Foot", 0, 0.02, -0.46, 1.08, 0.6, 0.3, 0.72)
		on(s .. "Foot", 0, 0.42, -0.16, 0.5, 0.18, 0.1, 1.3)
		on(s .. "Foot", 0, 0.42, 0.06, 0.5, 0.18, 0.1, 1.3)
		on(s .. "UpperArm", 0.06, -0.1, -0.45, 0.5, 0.07, 0.12, 0.78, 16) -- folds in the sleeve, a cuff with a button
		on(s .. "UpperArm", -0.06, -0.3, -0.45, 0.5, 0.07, 0.12, 0.78, -14)
		on(s .. "LowerArm", 0.04, 0.26, -0.45, 0.5, 0.07, 0.12, 0.78, 14)
		on(s .. "LowerArm", 0, -0.42, 0, 1.12, 0.18, 1.12, 1.35)
		on(s .. "LowerArm", 0, -0.42, -0.58, 0.14, 0.1, 0.1, 0.5)
		on(s .. " Leg", 0, 0, -0.5, 0.1, 0.9, 0.1, 1.25)
		on(s .. " Leg", 0, -0.42, -0.06, 1.14, 0.16, 1.2, 0.5)
		on(s .. " Arm", 0, -0.3, 0, 1.08, 0.08, 1.1, 1.35)
	end
end
local function toned(c, k) -- a tone darker or paler, and never out of its colour
	return if k < 1 then c:Lerp(Color3.new(0.24 * c.R, 0.12 * c.G, 0), 1 - k) else c:Lerp(WHITE, k - 1)
end

-- himself in stone: his parts as they stand now, without skin and clothes, both arms spread over the hall and all who stand in it
local function giant(w)
	local me, k = w.Me, nil
	local from = me.Root.CFrame * CF(0, -me.StandY, 0)
	local top, neck = me.StandY + 1, me.StandY
	local parts = {}
	for _, d in me.Model:GetDescendants() do
		local worn = d:IsA("BasePart") and d:FindFirstChildWhichIsA("WrapLayer") and d.Position.Y < me.Head.Position.Y - 0.5 * me.Head.Size.Y -- cloth that the engine bends round him: a copy hangs in its first shape, with arms of its own
		if d:IsA("BasePart") and d ~= me.Root and d.Transparency < 1 and not worn then
			local rel = from:ToObjectSpace(d.CFrame)
			table.insert(parts, { d = d, rel = rel })
			if d == me.Head then
				top, neck = rel.Position.Y + d.Size.Y / 2, rel.Position.Y - d.Size.Y / 2
			end
		end
	end
	k = TALL / math.max(top, 3)
	local arm = {} -- by a part's name: the turn about its shoulder
	local grown = {} -- by a part: how much larger than he its copy is
	for side, s in { Right = 1, Left = -1 } do
		local joint = me.Model:FindFirstChild(side .. "Shoulder", true) or me.Model:FindFirstChild(side .. " Shoulder", true)
		if joint and joint.Part0 then
			local at = CF(from:PointToObjectSpace((joint.Part0.CFrame * joint.C0).Position))
			for _, n in { "UpperArm", "LowerArm", "Hand", " Arm" } do
				arm[side .. n] = at * CFrame.Angles(0, 0, math.rad(112 * s)) * at:Inverse()
			end
		end
	end
	local base = w.Space * CF(ROUND + V(0, 18, 0)) * CFrame.Angles(0, math.pi, 0) -- it looks down the hall at him
	local g = { list = {}, base = base, k = k, neck = base * CF(0, neck * k, 0), side = 0 }
	for _, e in parts do
		local d, rel = e.d, e.rel
		local head = d == me.Head or d.Parent ~= me.Model and rel.Position.Y > neck -- with its hair and what it wears on it
		if head then
			local x, y, z = rel.RightVector.X * d.Size.X, rel.UpVector.X * d.Size.Y, rel.LookVector.X * d.Size.Z
			g.side = math.max(g.side, (math.abs(rel.Position.X) + (math.abs(x) + math.abs(y) + math.abs(z)) / 2) * k)
		end
		if arm[d.Name] then
			rel = arm[d.Name] * rel
		end
		local p = d:Clone()
		for _, x in p:GetChildren() do
			if x:IsA("SpecialMesh") then
				x.TextureId, x.VertexColor = "", V(1, 1, 1)
				if x.MeshType == Enum.MeshType.FileMesh then
					x.Scale *= k
					x.Offset *= k
				end
			elseif d == me.Head and x:IsA("Decal") then -- his own face, cut into it
				x.Color3 = NIGHT:Lerp(Color3.new(), 0.3)
				g.face = x
			elseif not x:IsA("DataModelMesh") then
				x:Destroy()
			end
		end
		local skin = nil
		if p:IsA("MeshPart") then
			if d == me.Head and not g.face and d.TextureID ~= "" then -- his face is painted on the head's own picture: that on a mesh whose colour can be laid over it
				local ok, native = pcall(function()
					return d.MeshSize
				end)
				if ok and native.Magnitude > 0.01 then
					skin = Instance.new("SpecialMesh")
					skin.MeshType, skin.MeshId, skin.TextureId, skin.Scale = Enum.MeshType.FileMesh, d.MeshId, d.TextureID, d.Size * k / native
					skin.VertexColor = V(ASLEEP.R, ASLEEP.G, ASLEEP.B)
					p:Destroy()
					p = Instance.new("Part")
					skin.Parent = p
				end
			else
				p.TextureID = ""
			end
		end
		p.Name = "Giant"
		p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
		p.Material, p.Color, p.Reflectance = if head and d ~= me.Head then Enum.Material.SmoothPlastic else Enum.Material.Marble, ASLEEP, 0 -- (on hair the grain is drawn out into smears)
		-- studs: what he wears lies in one plane with him here and there, and so do his left and right; on a giant that is a wide field of flicker
		grown[d] = 0.08 * (#g.list % 7) + (if string.find(d.Name, "^Right") then 0.04 else 0)
		local grow = grown[d] * V(1, 1, 1)
		p.Size = d.Size * k + grow
		if skin then
			skin.Scale *= p.Size / (d.Size * k)
		end
		p.CFrame = base * (rel.Rotation + rel.Position * k)
		p.Parent = w.Folder
		-- low = where a raised arm hangs again
		table.insert(g.list, { p = p, y = rel.Position.Y * k, at = p.CFrame, head = head, hair = head and d ~= me.Head, skin = skin, low = if arm[d.Name] then base * (e.rel.Rotation + e.rel.Position * k) else nil })
	end
	for _, e in parts do -- his suit, carved: each piece goes with the part it lies on, up with a raised arm and down again
		for _, c in CARVED do
			if e.d.Parent == me.Model and e.d.Name == c.Part then
				local on, size, turned = CF(c.At * e.d.Size) * CFrame.Angles(0, 0, math.rad(c.Turn)), c.Size * e.d.Size * k, arm[e.d.Name]
				local function place(rel)
					local at = rel * on
					return base * (at.Rotation + at.Position * k)
				end
				local p = Instance.new("Part")
				p.Name, p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = "Giant", true, false, false, false, false
				p.TopSurface, p.BottomSurface, p.Material, p.Color = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth, Enum.Material.Marble, toned(ASLEEP, c.Tone)
				p.Size, p.CFrame, p.Parent = size + (grown[e.d] + 0.06 + 0.06 * (#g.list % 3)) * V(1, 1, 1), place(if turned then turned * e.rel else e.rel), w.Folder
				table.insert(g.list, { p = p, y = ((if turned then turned * e.rel else e.rel) * on).Position.Y * k, at = p.CFrame, head = false, tone = c.Tone, low = if turned then place(e.rel) else nil })
			end
		end
	end
	local tier = math.clamp(tonumber(State.Profile and State.Profile.EquippedWingTier) or 1, 1, 16)
	-- his wings in relief: the pair, and before it the same pair twice more, smaller, each step in another gold. In one plain colour they were sheets
	g.wings, g.gilt, g.steps = Sets.Wings(tier, w.Folder), {}, {}
	for i, size in { 1, 0.8, 0.58 } do
		local wings = if i == 1 then g.wings else Sets.Wings(tier, w.Folder)
		local tone = if i == 1 then GILT:Lerp(BRONZE, 0.55) elseif i == 2 then GILT else GILT:Lerp(WHITE, 0.34)
		g.steps[i] = { wings = wings, size = size, on = CF(0, 0, -0.095 * k * (i - 1)) }
		for _, e in wings.all do
			if e.p:IsA("MeshPart") then
				e.p.TextureID = "" -- the stud tile would hide the stone's and the gold's colour, and so would the colours painted on the wings
				local s = Sets.Stone(ASLEEP)
				if s then
					s.Parent = e.p
					table.insert(g.gilt, { s = s, tone = if e.glow then tone:Lerp(WHITE, 0.4) else tone })
				end
			end
			table.insert(g.gilt, { p = e.p, tone = if e.glow then GOLD:Lerp(WHITE, 0.35) else tone })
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
	local rate = if st.film then st.film.Rate else 1
	local won = { { Text = if d.Reward == "Pedestal" then "+1 PEN SPACE" else string.format("+%d%% SPEED", EventsConfig.IndexReward.SpeedPct), Paint = "white", After = 0.55 / rate } }
	if money > 0 then
		table.insert(won, { Text = "+$" .. UITheme.fmtShort(money), Paint = "cash", After = 1.15 / rate })
	end
	st.cine.Title({ Line1 = string.upper((zone and zone.Name or "SECTION") .. " COMPLETE!"), Paint = Sets.Vivid(zone and zone.Colors.Accent or GOLD, 0.45, 1), At = at, Size = UDim2.fromScale(0.9, 0.26), Beats = won })
end

-- a pose of his own stands in the track under the name of a shared one, for the face that goes with that name (Sets: MOOD); what his own
-- differs from it lies on top. acts = { { scene second, shared pose, own pose, seconds into it } }
local function own(x, acts, T)
	local n = 0
	for i, a in acts do
		n = if T >= a[1] then i else n
	end
	for back = 0, 1 do
		local a = acts[n - back]
		if a then
			local e = smooth((T - acts[n][1]) / acts[n][4])
			e = if back == 0 then e else 1 - e
			local shared = BodyPose.POSES[a[2]]
			for _, j in JOINTS do
				x[j] = (x[j] or V()) + ((a[3][j] or V()) * math.rad(1) - (shared[j] or V())) * e
			end
		end
	end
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
			local s = { m = m, side = side, z = z, i = i, pose = -1, tall = ext.Y * k, deep = ext.Z * k, cf = w.Space * CF(side * ASIDE, 36, z), at = when(z + 74), on = K.hero + WAVE + STEP * (BAYS - i), u = -1, trim = b.trim, wash = b.wash, lamp = b.lamp, def = def, parts = {}, color = Sets.RarityColor(def.Rarity) }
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
					elseif string.find(p.Name, "Face") or string.find(p.Name, "^Eye") then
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
	w.day, w.sky, w.extra = 0, -1, {}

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
			local close = s.i == 5 -- the lens stands right before this one's face: in the full glow the picture went white as it woke
			FX.Burst(if close then "HallWakeNear" else "HallWake", function()
				return FXKit.layers(if close then nil else Sets.Core(80), R.twinkles(16), R.embers(26, 80))
			end, (s.cf * CF(-0.1 * s.side * s.deep, 0.42 * s.tall, 0.5 * s.deep + 6)).Position, s.color, 1)
			-- the stone breaks off it
			FX.Chunks({ At = mid, N = 22, R = s.tall * 0.42, Dir = V(-s.side * 0.5, 0.25, 0.7), Spread = 1.1, Speed = 74, Size = { 2, 6 }, Near = 26, Life = 1.5, G = 74, Colors = { STONE, ASLEEP, Color3.fromRGB(206, 208, 226) } })
			w.flash = 0.7
			Sets.Look({ Light = light(n / #w.statues * 0.7, true) }, 0.25)
		end })
		sound(s.at, "HitGlass", { Volume = 0.3, Pitch = 0.8 + 0.05 * n })
		sound(s.at + 0.02, "RockDebris", { Volume = 0.35 })
		cue(s.at + 0.3, { Sfx = "HitBoom", Opts = { Volume = 0.3, Pitch = 1.1 }, Do = function()
			local p = w.Space * V(s.side * ASIDE, 36, s.z)
			if s.i == 5 then -- the lens is at its face: any dust there is a white wall
				return
			end
			FX.Dust({ At = p + V(0, 1, 0), N = 10, R = 24, Out = 24, S0 = 4, S1 = 12, Life = 1, Color = WHITE:Lerp(accent, 0.15), Alpha = 0.6, Clear = (workspace.CurrentCamera.CFrame.Position - p) * V(1, 0, 1) }) -- at its feet, none at the lens: it hid who wakes there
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
		Hall.Words(st, UDim2.fromScale(0.5, 0.645)) -- on the gold and the floor under him
		local dusk = light(0.12)
		dusk.ClockTime = nil
		Sets.Look({ Light = dusk }, 0)
	end })
	sound(K.hero, "Fanfare")
	cue(K.hero + 0.06, { Do = function()
		me:Flap(1.4)
		FX.Ring({ At = w.Space * ALONE, R0 = 3, R1 = 70, Sec = 0.7, H = 7, Color = accent })
		FX.Burst("HallCheer", function()
			return FXKit.layers(R.confetti(36, accent, GOLD, 46), R.twinkles(12))
		end, w.Space * (ALONE + V(0, 7, 0)), accent, 1)
	end })
	sound(K.hero + 0.1, "WhooshBig", { Land = 0.75 })
	sound(K.hero + NOD, "HitBoom", { Volume = 0.25, Pitch = 0.7 })
	sound(K.hero + NOD, "MetalNod")
	cue(K.hero + WAVE, { Keep = true, Do = function()
		local day = light(1)
		day.ClockTime = nil
		Sets.Look({ Light = day }, STEP * BAYS)
	end })
	for _, s in w.statues do -- away from him, each a step higher, and each giant jumps a little
		cue(s.on, { Sfx = "CrystalRing", Opts = { Pitch = 0.7 + 0.07 * (BAYS - s.i), Volume = 0.5 } })
		sound(s.on, "HitBoom", { Volume = 0.18, Pitch = 1.3 })
	end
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
	shot({ At = w.past, Cam = { fourth.eyes + V(-fourth.side * 0.46, 0.2, 0.9) * (2.7 * fourth.head), fourth.eyes + V(-fourth.side * 0.38, 0.14, 0.92) * (2.2 * fourth.head) }, Look = fourth.eyes + V(0, 0.04 * fourth.head, 0), Mm = { 30, 34 }, Hand = 0.4 })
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
		return me.Head.Position - V(0, 0.35, 0)
	end, Mm = { 36, 44 }, Hand = 0.35, Soft = 0.2 })
	-- 10: from him backwards and up, past the statue's front to beside its head; a still view (Reduced Motion) is up there at once
	local x = math.clamp(w.giant.side + 9, 39, 49)
	local way = Sets.Curve(crane(x))
	local function up()
		return smooth(span(w.Film.T, K.hero + 0.1, K.hero + 1.45)) ^ 0.8
	end
	shot({ At = K.hero, Cam = function()
		return w.Space * (way(up()))
	end, Look = function()
		return w.Space * V(0, 1.6, ALONE.Z):Lerp(V(x - 88, -26, -605), smooth(span(up(), 0.3, 1))) -- he on the left, the golden head on the right
	end, Mm = { 26, 19 }, Hand = 0.12, Ease = "Out", Grade = { Tint = Color3.fromRGB(255, 246, 226), Contrast = 0.08, Saturation = 0.12, In = 0.4 } })

	for i, s in shots do
		s.Pace = PACE[i]
	end
	local track = { { 0, "flight", 0.01 }, { K.land - 0.16, "brace", 0.12 }, { K.land - 0.02, "filmLand", 0.06 }, { K.land + 0.35, "stand", 0.35 } }
	w.acts = { { K.hush + 0.1, "gasp", LOOKS_UP, 0.5 }, { K.open + 0.02, "gasp", BLOWN, 0.12 }, { K.face - 0.05, "gasp", THATS_ME, 0.4 }, { K.hero + 0.02, "cheer", LIKE_IT, 0.22 } }
	for _, a in w.acts do
		table.insert(track, { a[1], a[2], a[4] })
	end

	return {
		Length = K.Length, Settle = K.hero + 0.6, Shots = shots, Cues = cues,
		Track = track,
		Slow = { { At = K.open + 0.1, Speed = 0.2, For = 1.0, In = 0.06, Out = 0.12 } },
		Look = { Sky = d.ZoneId or 1, Turn = if d.ZoneId == 9 then 180 else 0, -- (the ship in the ninth sky has a beam with ruler-straight white edges: it stands behind the lens)
			 Haze = NIGHT:Lerp(WHITE, 0.45), Cloud = Color3.fromRGB(255, 226, 160), Light = light(0) },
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
	-- the hall goes dark before the last one; at the end its lights go on again, away from him
	local dark = 1 - 0.9 * smooth(span(T, K.hush, K.hush + 0.4))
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
		local dim = if T < K.hero then dark else 0.1 + 0.9 * span(T, s.on, s.on + 0.12)
		if u ~= s.shone or dim ~= s.dim then
			s.shone, s.dim = u, dim
			Sets.Paint(s.trim, NIGHT:Lerp(s.color:Lerp(WHITE, 0.5), u * dim)) -- the light in the groove, and what of it lies on the stone at both sides
			for _, p in s.trim do
				p.Material = if u * dim > 0.05 then Enum.Material.Neon else Enum.Material.SmoothPlastic -- unlit it is a dark groove, not a blue tape
			end
			Sets.Paint(s.wash, MARBLE:Lerp(s.color:Lerp(WHITE, 0.2), 0.6 * u * dim))
			Sets.Paint(S.run[s.i - 1], NIGHT:Lerp(w.accent:Lerp(NIGHT, 0.4), u * dim))
			s.lamp.Brightness = 2.9 * dim -- the same asleep and awake: a phone takes a changed lamp over piece by piece, with hard edges across the face
		end
		local v = smooth(span(T, s.at + 0.75, s.at + 1.45)) -- it turns to look after him
		local hop = span(T, s.on, s.on + 0.4) -- a little jump when its light goes on
		local pose = u + v + hop
		if pose ~= s.pose then
			s.pose = pose
			s.m:PivotTo(s.cf * CF(0, 11 * math.sin(math.pi * u) + 7 * math.abs(math.sin(math.pi * 2 * v)) + 9 * math.sin(math.pi * hop), 0) * CFrame.Angles(0, math.pi - s.side * (0.42 + 2.42 * v), 0))
		end
		-- the last picture has all of them: the far ones come back one by one behind his face
		local near = math.abs(workspace.CurrentCamera.CFrame.Position.Z - s.cf.Position.Z) < 330 or T >= K.face + 0.15 + 0.2 * math.max(0, 4 - s.i)
		if s.near ~= near then
			s.near = near
			s.m.Parent, s.lamp.Enabled = if near then w.Folder else nil, near
		end
	end
	local away = T >= K.land - 0.6
	local back = T >= K.hero -- the last picture looks the other way, back to the gate
	w.Show(S.before, T < w.past or back)
	w.Show(S.beyond, T >= w.past and not back)
	w.Show(S.peak, away and not back) -- between the columns of the hall only the near ones are seen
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
				e.p.Color = toned(ASLEEP:Lerp(GOLD, u):Lerp(WHITE, 0.4 * math.sin(math.pi * u)), e.tone or 1)
				if e.skin then
					local c = ASLEEP:Lerp(GILT, u):Lerp(WHITE, 0.4 * math.sin(math.pi * u))
					e.skin.VertexColor = V(c.R, c.G, c.B)
				end
				e.p.Material = if u > 0.5 or e.hair then Enum.Material.SmoothPlastic else Enum.Material.Marble
				e.p.Reflectance = 0.16 * u -- without the sky in it the gold reads as brown paint
			end
		end
		if g.face then
			g.face.Color3 = NIGHT:Lerp(Color3.new(), 0.3):Lerp(Color3.fromRGB(104, 52, 6), smooth((front - 0.86 * TALL) / 14))
		end
		Sets.Paint(S.ring, NIGHT:Lerp(GOLD, smooth((front + 14) / 20)))
	end
	local lit = smooth((front - TALL * 0.7) / 40)
	if lit ~= g.lit then
		g.lit = lit
		for _, e in g.gilt do
			if e.s then
				e.s.Color = ASLEEP:Lerp(e.tone, lit)
			else
				e.p.Color, e.p.Reflectance = ASLEEP:Lerp(e.tone, lit), 0.16 * lit
				e.p.Material = if lit > 0.5 then Enum.Material.SmoothPlastic else Enum.Material.Marble
			end
		end
	end
	local o = smooth(span(T, K.open, K.snap))
	local settle = math.sin(math.pi * span(T, K.snap, K.snap + 0.5)) * 7
	if o ~= g.o or settle ~= g.settle then
		g.o, g.settle = o, settle
		for _, s in g.steps do
			s.wings:Pose(g.back * s.on, 26 * o - settle, 74 * (1 - o) - 8 * o, 16 * o - settle * 1.4, 80 * (1 - o) - 12 * o, g.ws * s.size)
		end
	end
	if back then -- out of the picture its arms have come down (over a raised one the lens would see nothing of the hall) and it has bowed its head to him
		local nod = math.rad(-3 - 17 * math.sin(math.pi * smooth(span(T, K.hero + NOD, K.hero + NOD + 0.8))))
		if nod ~= g.nod then
			local turn = g.neck * CFrame.Angles(0, math.rad(56), 0) * CFrame.Angles(nod, 0, 0) * g.neck:Inverse() -- half to the lens beside it: from there one saw no eye and no cheek
			for _, e in g.list do
				if e.head then
					e.p.CFrame = turn * e.at
				elseif e.low and not g.nod then
					e.p.CFrame = e.low
				end
			end
			g.nod = nod
		end
	end
	S.light.Color = Sets.Warm(WHITE:Lerp(w.accent, 0.3)):Lerp(GOLD, span(T, K.rise, K.open))
	if back then -- he has a light of his own in the dark hall, or nobody finds him from up there
		S.light.Color = DAY
		S.light.Brightness, S.light.Parent.Position = 1.9, w.Space * (ALONE + V(0, 14, -9))
	elseif T < K.rise then
		S.light.Brightness, S.light.Parent.Position = 0.35 + 0.5 * w.flash, me.Root.Position + V(0, 9, -7)
	else -- it climbs the last statue
		S.light.Brightness, S.light.Parent.Position = 1.3 + 1.1 * w.flash, w.Space * (ROUND + V(0, 18 + math.clamp(front, 10, TALL * 0.8), 50))
	end
	S.gilt.Color, S.gilt.Brightness = GOLD, 0.95 * span(T, K.open, K.snap)
	S.gilt.Parent.Position = w.Space * (if back then ROUND + V(58, 146, 6) else LAND + V(2, 7, -10)) -- on his face, then on the gold beside the lens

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
		me.Flying, me.Grounded, me.Roll = false, true, 0
		me.Feet = w.Space * CF(if back then ALONE else LAND)
	end
	local x = w.extra
	table.clear(x)
	if T >= K.face and T < K.hero then -- he takes it in from crown to feet, and taps himself on the chest: that one is me
		local t = T - K.face
		x.Neck = V(0.08 * math.sin(t * 5), 0.1 * math.sin(t * 3.2), 0)
		x.LElbow = V(-0.28 * math.abs(math.sin(math.pi * 3 * span(t, 0.4, 0.95))))
	end
	own(x, w.acts, T)
	me.Extra = x
	me.Look = if T > K.land + 0.3 and T < K.hero then g.back.Position + V(0, 20 * smooth(span(T, K.rise, K.open)), 0) else nil
	if T >= K.land - 0.4 and T < K.land + 0.3 then
		me:Mode("flare")
	elseif T >= K.land + 0.3 and T < K.open then
		me:Mode("idle")
	elseif T >= K.open and T < K.hero then
		me:Mode("shake")
	elseif T >= K.hero + NOD + 0.5 then -- he answers the nod
		me:Mode("hop")
	end
end

function Hall.Clean(w)
	for _, s in w.statues do
		s.m:Destroy()
	end
	for _, e in w.giant.list do
		e.p:Destroy()
	end
	for _, s in w.giant.steps do
		s.wings.Model:Destroy()
	end
end

return Hall
