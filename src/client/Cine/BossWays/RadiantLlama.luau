--!nocheck
-- Cine/BossWays/RadiantLlama (docs/BOSS_REVEALS.md): above the clouds, the last night before dawn. Its sign is a gate of gold steps with a sun in it, on the highest peak. 3 A pillar of light comes
-- down through the gate and walks: steps of cloud build themselves before it, and each sinks under a foot that nobody sees; at the end two legs like pillars stand in the light. 4 Those legs come down
-- one by one right before us, out of the light, onto the clouds. 5 It rises out of the clouds before the first light, and its mane opens ray by ray like a sunrise. 6 The light comes down into the gate on
-- its head, it bows over us, and its call is light and wind; then all is white. No lightning and no bite (Gentle): everything here is a procession, slow, upright, silent between two steps.
-- Its home is the terrace of the sunrise. Models: tools/art/boss_sets/RadiantLlama.py, skies: tools/boss_skies/RadiantLlama.py
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local LuckMath = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("LuckMath"))
local Flight = script.Parent.Parent.Parent:WaitForChild("Flight")
local FXKit = require(Flight:WaitForChild("FXKit"))
local Shine = require(Flight:WaitForChild("Shine"))
local Sets = require(script.Parent.Parent:WaitForChild("Sets"))
local Stage = require(script.Parent.Parent:WaitForChild("BossStage"))

local TX = FXKit.T
local V, CF, ANG, RGB, rad, PI = Vector3.new, CFrame.new, CFrame.Angles, Color3.fromRGB, math.rad, math.pi
local smooth, span = Sets.Smooth, Sets.Span
local UP, WHITE = Vector3.yAxis, Color3.new(1, 1, 1)
local HIGH, INSIDE = Stage.HIGH, Stage.INSIDE

local LIGHT, ROSE, PALE = RGB(255, 190, 92), RGB(255, 110, 140), RGB(255, 236, 200)
local NIGHT, DAWN = RGB(206, 176, 232), RGB(255, 196, 200) -- the clouds before and after the first light
local PEAK = V(0, 27, -6) -- where the gate stands
local SUN = PEAK + V(0, 23.5, 0)
local STAND = V(-4, 21, 39) -- on the stair
local SITE = V(0, 6, -60)
local STEPS = 8
local RAYS = { 36, 57, 78, 99, 120 } -- its mane: degrees from the top; folded all of them hang at 170
local WAY = { V(12, 58, 4), V(118, 68, 20), V(-13, 12, 91) } -- the stair of cloud: out of the gate, round to the right, down to us
local LANDS = { { "FR", V(-31, 0, 36), 6.82, 0.12 }, { "FL", V(35, -5, 8), 7.24, -0.08 }, { "HR", V(-12, -9, -66), 7.56, 0.05 } } -- picture 4: which leg, where, when it stands, how far it is turned
local BIG = 2.5
local TOES = { FL = V(-0.73, 0, -1.43) * 15, FR = V(0.73, 0, -1.1) * 15, HL = V(-0.71, 0, 0.77) * 15, HR = V(0.71, 0, 0.94) * 15 } -- the middle of each foot in the model

local function way(u)
	local a, b, c = WAY[1], WAY[2], WAY[3]
	return a:Lerp(b, u):Lerp(b:Lerp(c, u), u)
end

local function tint(list, color) -- (not Sets.Paint: w.Show leaves a word in the list)
	for _, p in ipairs(list) do
		p.Color = color
	end
end

-- a pillar of light: sheets of fine lines that turn slowly about each other, a soft broad ray round them, a glow at its foot
local function pillar(w, n)
	local r = { list = {} }
	for i = 1, n do
		local soft = i % 3 == 0
		r.list[i] = Stage.Stream(w, { Tex = if soft then TX.beamSoft or Stage.STRANDS else if i % 2 == 0 then Stage.STRANDS else Stage.FAR, Tile = 190 + 30 * (i % 4), Speed = 0.7 + 0.2 * (i % 3), W0 = 10, Segments = 10, Glow = 0.75,
			Color = ColorSequence.new(PALE, if i % 2 == 0 then LIGHT else ROSE), Fade = { 0, 1, 0.15, 0.5, 0.85, if soft then 0.45 else 0.2, 1, 0.65 } })
	end
	r.at = w.Light(0).Parent
	r.glow = Shine.Halo(r.at, { Color = LIGHT, Size = 60, Alpha = 0.6 })
	function r.At(T, foot, wide, much, high)
		for i, q in r.list do
			q.x.Enabled = much > 0.03
			if q.x.Enabled then
				local a = 2.4 * i + 0.5 * T
				local off = V(math.cos(a), 0, math.sin(a)) * wide * 0.26 * (i / #r.list)
				local top = foot + off * 1.6 + UP * (high or 380)
				q.At(top, top:Lerp(foot + off, 0.33), top:Lerp(foot + off, 0.66), foot + off)
				q.x.Width0, q.x.Width1 = 1.3 * wide * much, wide * (0.4 + 0.6 * much)
				q.x.Brightness = 0.4 + 0.8 * much
			end
		end
		r.glow.Show(much * 0.9)
		if much > 0.03 then
			r.at.CFrame = w.Space * CF(foot + UP * 4)
			r.glow.Size(1.7 * wide)
		end
	end
	return r
end

-- one leg by itself, its foot on `at` (set space), `up` studs over it
local function leg(w, name, at, up, k, yaw, lean)
	local b = w.boss
	local root = w.Space * CF(at + UP * up) * ANG(rad(lean or 0), PI + yaw, 0)
	for _, j in { "Shin" .. name, "Leg" .. name } do
		b.Hang(j, root * CF((b.at[j] - TOES[name]) * k), k)
	end
end

local function build(w, S, home)
	local few = S.few
	table.insert(S.place, w.Prop("RadiantLlamaPeak", CF()))
	for _, q in { { -300, -470, 16, 1.3 }, { 360, -560, -20, 1.6 }, { 120, -760, 8, 1.2 }, { -640, -420, 40, 1.8 }, { 700, -330, -50, 1.5 } } do
		table.insert(S.out, w.Prop("RadiantLlamaFar", CF(q[1], -14, q[2]) * ANG(0, rad(q[3]), 0), q[4]))
	end
	-- one sea of clouds for all pictures: it is moved to where it is needed
	S.sea, S.rest = w.Sea(0, 2.5, NIGHT, 3, V(0, 0, -260), if few then 2 else 3), {}
	for i, p in S.sea do
		S.rest[i] = w.Space:ToObjectSpace(p.CFrame)
	end
	S.steps = {}
	for i = 1, STEPS do
		local m = w.Prop("RadiantLlamaStep", CF(), 0.7)
		S.steps[i] = { m, rim = Sets.Parts(m, "GlowRim"), i = i }
	end
	S.big = {} -- the three it steps on right before us; with two more the clouds it rises out of
	for i = 1, 5 do
		local m = w.Prop("RadiantLlamaStep", CF(), 2.1)
		S.big[i] = { m, rim = Sets.Parts(m, "GlowRim") }
	end
	S.puffs = {}
	for i = 1, if few then 6 else 10 do
		S.puffs[i] = w.Cloud("Puff1", CF(), 1.15 + 0.3 * (i % 3), NIGHT)
	end
	S.heaps = {} -- clouds that stand round the peak and before the lens
	for i, q in { { "Bank", -104, 2, 74, 0.8, 0.3 }, { "Bank", 112, 0, 40, 0.8, -0.5 }, { "Bank", -4, 0, 106, 0.56, 0.12 }, { "Puff1", -56, 12, 64, 1.7, 0.4 }, { "Puff1", 58, 9, 70, 1.6, 2.9 }, { "Puff1", -84, 4, 142, 1.8, 0.2 }, { "Puff1", 74, 3, 128, 1.7, 3.3 } } do
		if i <= 5 or not few then
			S.heaps[i] = w.Cloud(q[1], CF(q[2], q[3], q[4]) * ANG(0, q[6], 0), q[5], NIGHT)
			table.insert(S.place, S.heaps[i])
		end
	end
	for _, list in { S.steps, S.big } do -- (whose colour is to change with the light)
		for _, q in list do
			for _, m in ipairs(q) do
				for _, p in Sets.Parts(m) do
					if not p.Name:find("Glow", 1, true) then
						q.skin = q.skin or {}
						table.insert(q.skin, p)
					end
				end
			end
		end
	end
	S.pillar = pillar(w, if few then 5 else 8)
	S.second = pillar(w, if few then 3 else 5) -- it falls into the gate on its head
	S.rays = {} -- the light of the sun in the gate, over the stair to us
	for i = 1, if few then 3 else 5 do
		S.rays[i] = Stage.Shafts(w, { Color = if i % 2 == 0 then ROSE else LIGHT })
	end
	S.torn = {} -- the storm up here: tatters of cloud that the wind tears off the peak
	for i = 1, if few then 2 else 4 do
		S.torn[i] = Stage.Mist(w, { High = 34 + 12 * i, Color = RGB(196, 150, 214), Speed = 0.32 + 0.09 * i, Tile = 210 + 40 * i, Glow = 0.2 })
	end
	S.low = {} -- mist that lies between the heaps of cloud, before the peak
	for i = 1, if few then 2 else 3 do
		S.low[i] = Stage.Mist(w, { High = 26, Color = RGB(226, 176, 220), Speed = 0.05 * (if i == 2 then -1 else 1), Tile = 150 + 60 * i, Glow = 0.25 })
		S.low[i].At(V(-240, 10, 132 - 34 * i), V(240, 12, 118 - 34 * i), 3)
	end
	S.fan = {} -- the rays of its mane go on as rays of light
	for i = 1, #RAYS * 2 do
		S.fan[i] = Stage.Shafts(w, { Color = if i % 2 == 0 then LIGHT else RGB(255, 150, 150) })
	end
	S.stars = {} -- stars that fall
	for i = 1, 4 do
		S.stars[i] = Stage.Stream(w, { Tex = TX.trail or Stage.STRANDS, W0 = 5, W1 = 1.5, Segments = 2, Glow = 1, Color = PALE, Fade = { 0, 0, 0.3, 0.3, 1, 1 } })
		S.stars[i].x.TextureMode, S.stars[i].x.TextureLength, S.stars[i].x.TextureSpeed = Enum.TextureMode.Stretch, 1, 0
	end
	S.rings = {}
	for i = 1, 3 do
		S.rings[i] = Stage.Foam(w, { Color = PALE })
	end
	S.clouds = { Stage.Splash(w, if few then 5 else 8, { Color = RGB(255, 222, 226) }), Stage.Splash(w, if few then 5 else 8, { Color = RGB(255, 222, 226) }) }
	S.call = Stage.Rings(w, { Color = PALE })
	S.dawnAt = w.Light(0).Parent
	S.dawn, S.dawn2 = Shine.Halo(S.dawnAt, { Color = LIGHT, Size = 80, Alpha = 0.75 }), Shine.Halo(S.dawnAt, { Color = ROSE, Size = 80, Alpha = 0.6 })
	S.veilAt = w.Light(0).Parent
	S.veil = Shine.Halo(S.veilAt, { Color = PALE, Size = 90, Alpha = 0.8 }) -- what hides the rest of it above its legs
	S.moon = w.Light(60) -- a pale light on the clouds right before the lens
	S.moon.Color = RGB(222, 206, 255)
	S.warm = w.Light(60)
	S.warm.Color = LIGHT
	S.wind = w.Emitter(CF(), V(26, 20, 10), { tex = TX.line or TX.streak, rate = 90, life = NumberRange.new(0.5, 0.9), size = FXKit.seq({ 3, 6 }, 1.5), alpha = FXKit.fade(0.35, 0.1, 0.6), speed = NumberRange.new(90, 150), orient = Enum.ParticleOrientation.VelocityParallel, light = 0.8, color = ColorSequence.new(PALE) })
	S.grains = w.Emitter(CF(), V(40, 60, 40), { tex = TX.twinkle or TX.glow, book = if TX.twinkle then "loop" else nil, rate = 34, life = NumberRange.new(0.9, 1.8), size = FXKit.seq({ 0, 3.4, 0 }, 1.6), alpha = FXKit.fade(0, 0.2, 0.7), speed = NumberRange.new(1, 5), accel = V(0, -6, 0), light = 1, color = ColorSequence.new(PALE, LIGHT) })
	-- its home
	home("RadiantLlamaTerrace", CF(0, 0, 0))
	Sets.Paint(Sets.Parts(home("RadiantLlamaPlinth", CF(0, -7.4, 4)), "GlowRing"), RGB(232, 120, 90))
	home("RadiantLlamaStep", CF(-30, 9.6, 66), 0.36)
	for _, side in { -1, 1 } do
		for i, q in { { 84, 34, 0.55 }, { 96, -22, 0.7 }, { 112, -84, 0.9 } } do
			Sets.Paint(Sets.Parts(home("RadiantLlamaLamp", CF(q[1] * side, 0, q[2]), q[3]), "GlowSun"), RGB(168, 84, 36))
		end
		Sets.Paint(Sets.Parts(home("RadiantLlamaSign", CF(134 * side, -3, -118) * ANG(0, -0.32 * side, 0), 1.9), "GlowSign"), RGB(168, 92, 40))
	end
	for _, q in { { -150, 64, -176, 1.2, 0.3 }, { 156, 58, -170, 1.2, -0.4 }, { 10, 52, -250, 1.5, 0.1 } } do -- the clouds stand high behind the terrace
		table.insert(S.home, w.Cloud("Bank", CF(HIGH + V(q[1], q[2], q[3])) * ANG(0, q[5], 0), q[4], RGB(255, 214, 206)))
	end
	S.motes = w.Emitter(CF(HIGH + V(0, 60, -20)), V(220, 120, 190), { tex = TX.twinkle or TX.glow, book = if TX.twinkle then "loop" else nil, rate = 34, life = NumberRange.new(1.4, 2.6), size = FXKit.seq({ 0, 5, 0 }, 3), alpha = FXKit.fade(0, 0.2, 0.7),
		speed = NumberRange.new(0.5, 2.5), color = ColorSequence.new(PALE), light = 1 })
end

-- when step i of the stair is there, and when the light sets its foot on it
local function comes(i, K)
	return K.stair + 0.2 * (i - 1)
end

-- how high it stands in 5, 0 to 1
local function lift(T, K)
	return 1 - (1 - span(T, K.rise - 0.1, K.strike - 0.1)) ^ 2.4
end

return Stage.New({
	Id = "RadiantLlama",
	Light = LIGHT, High = ROSE, Pale = PALE, EyeLight = RGB(255, 236, 190), LampColor = RGB(255, 214, 190), White = RGB(255, 243, 222), Dark = RGB(34, 24, 74), DoorCloud = RGB(150, 122, 190), ShaftColor = RGB(255, 214, 190),
	Gentle = true, Burn = 0.86, Dim = { 0.5, 0.66 }, Dead = 0.03,
	Chance = "1 in " .. LuckMath.FormatOneIn(LuckMath.ShownOneIn(1, { SpeciesId = "RadiantLlama", SizeTier = "Normal", MutMod = "None" })),
	-- its own seconds: the stair begins; two legs stand in the light; its mane opens
	Times = { near = 6.4, rise = 7.8, strike = 9.3, bolt = 9.45, roar = 10.1, gulp = 10.8, home = 11.55, word = 12.05, still = 12.9, End = 14.5, stair = 4.45, legs = 5.62, mane = 8.35 },
	Stills = { 1.6, 3.9, 6.2, 7.6, 9.25, 10.4, 13.3 },
	Sign = { At = PEAK, Fire = SUN + V(0, 0, 8), Behind = V(0, 2, -64), Tint = RGB(196, 186, 214), Sleep = { RGB(74, 40, 58), RGB(74, 40, 58) } },
	Stand = STAND,
	Sky = { "96957709494664", "91468728752747", "112759946465657", "127755266230094", "129673582388178", "89342570978978" }, -- Bk Dn Ft Lf Rt Up
	GreySky = { "121797084273616", "82467478944437", "127626630749357", "85123336204887", "81325969431818", "98964013074006" },
	HomeSky = { "135363378064407", "95467077276686", "132383256232599", "97482391806178", "126810437127930", "85210459297559" },
	EyeAt = function(_, shot)
		return if shot == 5 then Stage.Toward(0, 30) else Stage.Toward(if shot == 3 then 24 else 6, 62)
	end,
	SkyTurn = function(_, T, shot) -- the line of morning: a little to the right, then behind it
		return ANG(0, -rad((if shot <= 2 then 9 elseif shot == 3 then 26 else 0) + 0.3 * T), 0)
	end,
	Suns = { { 15.4, -30, 1.1 }, { 15.4, -30, 1.1 }, { 14.6, 40, 1.4 }, { 14.6, 46, 1.6 }, { 15.2, 10, 1.7 }, { 9.4, 58, 1.8 } },
	Storm = { ClockTime = 10.6, Brightness = 1.3, ExposureCompensation = 0, FogEnd = 9000, Ambient = RGB(138, 108, 164), OutdoorAmbient = RGB(150, 114, 170), AtmosphereDensity = 0.26, AtmosphereColor = RGB(214, 140, 186), AtmosphereDecay = RGB(112, 60, 140) },
	Hall = { ClockTime = 11, Brightness = 1.9, ExposureCompensation = 0, FogEnd = 9000, Ambient = RGB(194, 152, 166), OutdoorAmbient = RGB(204, 156, 168), AtmosphereDensity = 0.2, AtmosphereColor = RGB(255, 206, 190), AtmosphereDecay = RGB(226, 120, 140) },
	Mist = RGB(188, 134, 196), MistMuch = 0.4, MistSpeed = 40,
	Grade = { Tint = RGB(250, 242, 255), Contrast = 0.15, Saturation = -0.1, Brightness = -0.03, In = 0.05 },
	HomeGrade = { Contrast = 0.05, Saturation = -0.03, In = 0.05 },
	Air = function() -- fine ice that the wind carries off the peak
		return { tex = TX.glow, Box = V(170, 80, 130), rate = 50, life = NumberRange.new(1.2, 2.2), size = FXKit.seq({ 0.3, 0.55, 0.3 }, 0.2), alpha = FXKit.fade(0.25, 0.2, 0.7), speed = NumberRange.new(1, 4), accel = V(-22, -1, 5), light = 0.7, color = ColorSequence.new(RGB(255, 226, 236)) }
	end,
	HomeAir = function()
		return { tex = TX.glow, Box = V(150, 90, 130), rate = 30, life = NumberRange.new(3, 5), size = FXKit.seq({ 0.4, 0.6, 0.4 }, 0.3), alpha = FXKit.fade(0.15, 0.2, 0.6), speed = NumberRange.new(0.5, 2), accel = V(0.4, 1.1, 0), light = 0.9, color = ColorSequence.new(RGB(255, 232, 190)) }
	end,
	Build = build,
	Sounds = { bed = "BedDawn", cue = "CueWonder", wake = "BellToll", choir = "ChoirSwell", light = "SparkleRise", home = "BedDawn" },

	Rim = "Neck", RimWide = 1.1, Drips = {},
	FoamColor = RGB(255, 214, 226),
	Floaters = { Color = RGB(255, 226, 190), Rise = 1.6 },
	Wind = V(-34, 2, 8), ShaftMuch = 0.45,
	EyeSize = 13,
	Lens = { From = V(-15, 9, 24), To = V(-8, 10, 4), Sky = 8, Off = V(0, 7, 4), Mm = { 25, 23 } },
	Stroke = { From = V(0, 420, -120), To = { "Crown", "Tip1", "Tip2" } },
	Home = { At = V(0, 0, 4), Him = V(-29, 9.8, 66), HimTurn = -14 },
	Poses = {
		rise = { Neck = { -4 }, Head = { -2 }, Jaw = { 0 } },
		struck = { Neck = { 30 }, Head = { 20 }, Jaw = { 0 } },
		roar = { Neck = { 26 }, Head = { 0 }, Jaw = { 30 }, Mane = { -6 } },
		gulp = { Neck = { 26 }, Head = { 0 }, Jaw = { 30 }, Mane = { -6 } },
		home = { Neck = { 3 }, Head = { 9 }, Jaw = { 0 } },
	},
	Breath = function(m)
		local b = m.breath
		return {
			Neck = { 0.9 * b, 0, 1.2 * math.sin(0.8 * m.T) }, Head = { 0.8 * math.sin(1.7 * m.T - 0.7) }, EarL = { 0, 0, 1.6 * b }, EarR = { 0, 0, -1.6 * b }, Tail = { 0, 0, 6 * math.sin(1.1 * m.T) }, Jaw = { if m.home then 1.5 + 1.5 * b else 0 },
		}
	end,
	Root = function(w, T, shot, K)
		return CF(SITE + V(0, -96 + 96 * lift(T, K), 0)) * ANG(0, PI - (if shot == 5 then 0.16 else 0.1), 0)
	end,
	Limbs = function(w, T, shot, K, turns) -- its mane: folded behind its neck, then ray after ray up to both sides, the lowest first
		for i, a in RAYS do
			local late = 0.07 * (5 - i)
			local open = if shot == 7 then 1 else smooth(span(T, K.mane + late, K.mane + 0.62 + late))
			local sway = if w.Calm then 0 else 1.6 * math.sin(1.1 * T + 0.8 * i)
			local turn = rad((170 - a) * (1 - open) + sway * open)
			turns["RayL" .. i], turns["RayR" .. i] = ANG(0, 0, turn), ANG(0, 0, -turn)
		end
	end,

	Shots = function(w, K)
		return {
			-- wide, low over the clouds: the peak with the gate, he on its stair; on the stair, up at the gate
			{ Cam = { V(-34, 15, 206), V(-21, 16, 164) }, Look = { V(11, 58, 0), V(9, 54, 0) }, Mm = { 22, 22.5 }, Hand = 0.1, Ease = "Out" },
			{ Cam = { V(8, 18, 84), V(6, 19, 75) }, Look = { V(0, 47, 0), V(0, 50, 0) }, Mm = { 21, 22 }, Hand = 0.1 },
			-- the light comes down through the gate and walks to us over the clouds
			{ Cam = { V(-44, 17, 142), V(-30, 18, 138) }, Look = { V(16, 56, 0), V(32, 46, 6), V(36, 40, 20) }, Mm = { 19.5, 20 }, Hand = 0.16, Ease = "InOut" },
			-- between its legs
			{ Cam = { INSIDE + V(6, 5.5, 94), INSIDE + V(2, 7, 82) }, Look = { INSIDE + V(-12, 22, 24), INSIDE + V(4, 35, -4) }, Mm = { 18, 17.5 }, Hand = 0.2, Ease = "InOut" },
			{ Cam = { V(-12, 9.5, 66), V(-9, 10, 54) }, Look = { V(0, 46, -60), V(0, 69, -60) }, Mm = { 18.5, 17.5 }, Hand = 0.2, Ease = "Out" },
		}
	end,

	Cues = function(w, K, cue, sound)
		sound(0, "GlideWind", 0.35, 0.8)
		sound(1.2, "StarWhistle", 0.12, 0.5)
		sound(K.wake + 0.35, "HarpGliss", 0.35, 0.7)
		sound(K.light - 0.1, "RiserReverse", 0.25, 0.8)
		sound(K.light + 0.2, "ChoirHit", 0.3, 0.7)
		for i = 1, STEPS do -- a bell for every step, higher and higher
			sound(comes(i, K) + 0.1, "HarpNote", 0.4, 0.62 + 0.07 * i)
			if i % 2 == 0 then
				cue(comes(i, K) + 0.16, { Sfx = "HitSub", Opts = { Volume = 0.3, Pitch = 1.1 }, Shake = { 0.22, 0.2 } })
			end
		end
		for i, q in LANDS do
			cue(q[3], { Sfx = "HitCrater", Opts = { Volume = 0.65 - 0.1 * i, Pitch = 0.62 }, Shake = { 1.3 - 0.25 * i, 0.4 } })
			sound(q[3] + 0.02, "BellToll", 0.4, 0.5 + 0.06 * i)
			sound(q[3] - 0.34, "WhooshLow", 0.4, 0.6)
		end
		cue(K.rise, { Sfx = "HitBoom", Opts = { Volume = 0.4, Pitch = 0.55 }, Shake = { 0.7, 1.2 } })
		sound(K.rise + 0.05, "ChoirSwell", 0.5, 0.9)
		sound(K.rise + 0.1, "StoneRise", 0.35, 0.6)
		for i = 1, 5 do
			sound(K.mane + 0.12 + 0.13 * i, "HarpNote", 0.35, 0.9 + 0.12 * i)
		end
		sound(K.mane + 0.1, "WingUnfurl", 0.45, 0.6)
		cue(K.bolt, { Sfx = "HitMagic", Opts = { Volume = 0.6, Pitch = 0.7 }, Shake = { 0.6, 0.5 } })
		cue(K.roar + 0.1, { Sfx = "TrumpetCall", Opts = { Volume = 0.6, Pitch = 0.5 }, Shake = { 0.7, 1 } })
		sound(K.roar + 0.1, "WhooshBig", 0.5, 0.5)
		sound(K.roar + 0.2, "ChoirHit", 0.5, 0.6)
	end,

	Him = function(w, T, shot, K)
		if shot == 3 then -- he turns to the light that walks past him
			return CF(STAND), way(span(T, K.stair, comes(STEPS, K))) + UP * 14
		elseif shot == 4 then
			return CF(INSIDE + V(7, 0.5 - 1.5 * Stage.Swing(T - LANDS[1][3], 9, 4), 46)), INSIDE + V(-8, 52, 10)
		elseif shot >= 5 then
			return CF(if shot == 5 then V(21, 8.5, 4) else V(15, 6, -8)), SITE + V(0, 84, 0)
		end
		return nil, if T > K.wake then SUN else nil
	end,

	Step = function(w, T, shot, K)
		local S = w.Set
		local morning = if shot == 7 then 1 elseif shot >= 5 then smooth(span(T, K.mane, K.bolt + 0.3)) else 0
		S.motes.Enabled = shot == 7 and not w.Calm
		-- the clouds: where this picture has them, breathing; violet at night, rose in the light
		local place = if shot == 7 then HIGH + V(0, -46, -30) elseif shot == 4 then INSIDE + V(0, -46, 0) elseif shot >= 5 then V(0, 2, 0) else V(0, 13, 0)
		for i, p in S.sea do
			p.CFrame = w.Space * CF(place + UP * 1.6 * math.sin(0.7 * T + 1.9 * i)) * S.rest[i]
		end
		if w.morning ~= morning then
			w.morning = morning
			local c = NIGHT:Lerp(DAWN, morning)
			for _, p in S.sea do
				p.Color = c
			end
			tint(S.puffs, RGB(232, 208, 246):Lerp(RGB(255, 222, 218), morning))
			for _, list in { S.steps, S.big } do
				for _, q in list do
					tint(q.skin, RGB(206, 178, 224))
				end
			end
		end
		-- tatters in the wind, stars that fall
		for i, m in S.torn do
			m.Show(if shot <= 3 then 0.5 elseif shot == 5 or shot == 6 then 0.35 * (1 - morning) else 0)
			if w.tore ~= shot then
				local z = if shot >= 5 then -150 + 40 * i else -70 + 34 * i
				m.At(V(250, 20 + 16 * i, z - 30), V(-250, 34 + 22 * i, z + 20), 6)
			end
		end
		w.tore = shot
		for _, m in S.low do
			m.Show(if shot <= 3 then 0.6 else 0)
		end
		for i, q in S.stars do
			local u = (T - ({ 0.7, 1.9, 3.1, 4.7 })[i]) / 0.7
			q.x.Enabled = shot <= 3 and u > 0 and u < 1 and not w.Calm
			if q.x.Enabled then
				local from = V(-120 + 190 * i % 330, 330 + 30 * (i % 2), -700)
				local at = from + V(-230, -120, 0) * u
				q.At(at, at + V(12, 6, 0), at + V(34, 18, 0), at + V(60, 31, 0) * math.min(3 * u, 1))
			end
		end
		-- the sun in the gate shines over the stair
		local shine = if shot == 2 then smooth(span(T, K.wake + 0.15, K.wake + 0.9)) elseif shot == 3 then 0.8 * (1 - span(T, K.stair, K.stair + 0.6)) else 0
		for i, m in S.rays do
			m.Show(shine * 0.55)
			if shine > 0 then
				local a = (i - (#S.rays + 1) / 2) / #S.rays
				m.x.Width0, m.x.Width1 = 7, 40
				m.At(SUN + V(6 * a, 0, 4), V(84 * a, 6 - 14 * math.abs(a), 84))
			end
		end
		-- the pillar of light: through the gate; then it walks down the stair of cloud; behind the legs; round it as it rises
		local foot, wide, much = SUN, 40, 0
		if shot == 3 then
			much = smooth(span(T, K.light, K.light + 0.22))
			local i = math.clamp(math.floor((T - K.stair) / 0.2) + 1, 0, STEPS)
			local function on(n)
				return if n < 1 then SUN - UP * 20 else way((n - 0.5) / STEPS)
			end
			local t = if i < 1 then 1 else math.clamp((T - comes(i, K)) / 0.15, 0, 1)
			foot = on(i - 1):Lerp(on(i), smooth(t)) + UP * 7 * math.sin(PI * t) + V(14, 0, -22) * smooth(span(T, K.legs - 0.5, K.legs)) -- from step to step; behind the legs once they are there
			wide = if T > K.legs - 0.4 then 34 + 16 * smooth(span(T, K.legs - 0.4, K.legs)) else 34
		elseif shot == 4 then
			foot, wide, much = INSIDE + V(4, -12, -40), 150, 0.8
		elseif shot == 5 or shot == 6 then
			foot, wide = SITE + V(0, 0, -34), 120
			much = 0.9 * (1 - 0.75 * smooth(span(T, K.mane + 0.3, K.strike + 0.2))) * (1 - smooth(span(T, K.bolt, K.roar)))
		end
		S.pillar.At(T, foot, wide, much)
		-- the steps of cloud: each comes up out of nothing before the light and sinks a little under a foot
		for i, q in S.steps do
			local t = T - comes(i, K) + 0.16
			local on = shot == 3 and t > 0
			w.Show(q, on)
			if on then
				local grown = smooth(math.min(t / 0.26, 1))
				local at = way((i - 0.5) / STEPS)
				local ahead = way(math.min((i + 0.2) / STEPS, 1)) - at
				local dip = -2.6 * Stage.Swing(t - 0.28, 7, 3.4)
				q[1]:ScaleTo(0.7 * (0.12 + 0.88 * grown) * (1 + 0.12 * math.sin(PI * math.min(t / 0.4, 1))))
				q[1]:PivotTo(w.Space * CF(at + UP * (dip - 9 * (1 - grown))) * ANG(0, math.atan2(-ahead.Z, ahead.X), 0))
				tint(q.rim, RGB(120, 60, 78):Lerp(RGB(255, 196, 104), math.exp(-1.1 * math.max(t - 0.28, 0)) * (if t > 0.24 then 1 else 0.3)))
			end
		end
		local now = math.floor((T - K.stair) / 0.2) + 1
		for k, r in S.rings do -- light that runs out over the step from where the foot stands
			local i = now - (now - k) % 3
			if shot == 3 and i >= 1 and i <= STEPS then
				r.Play(T, comes(i, K) + 0.12, way((i - 0.5) / STEPS) + UP * 0.5, 4, 22, 0.6)
			elseif shot == 4 then
				r.Play(T, LANDS[k][3], INSIDE + LANDS[k][2] + UP * 0.6, 12, 62, 0.9)
			else
				r.Play(-9, 0, UP, 1, 2, 1)
			end
		end
		-- the clouds it steps on in 4
		for i, q in S.big do
			w.Show(q, shot == 4 and i <= 3 or shot == 5 or shot == 6)
			if shot == 5 or shot == 6 then
				local at = ({ V(0, 7, -60), V(-78, 4, -36), V(80, 5, -44), V(26, 5.6, 22), V(-52, 2, 34) })[i]
				q[1]:PivotTo(w.Space * CF(at + UP * (0.7 * math.sin(1.1 * T + 2 * i) + (if i == 1 then 5 * math.sin(PI * span(T, K.rise - 0.1, K.rise + 0.9)) else 0))) * ANG(0, 0.7 * i, 0))
				tint(q.rim, RGB(120, 60, 78):Lerp(RGB(255, 170, 110), 0.3 + 0.7 * morning))
			elseif shot == 4 and i <= 3 then
				local t = T - LANDS[i][3]
				q[1]:PivotTo(w.Space * CF(INSIDE + LANDS[i][2] + UP * (-3.4 * Stage.Swing(t, 8, 3))) * ANG(0, 0.3 * i, 0))
				tint(q.rim, RGB(120, 60, 78):Lerp(RGB(255, 196, 104), if t > 0 then math.exp(-0.7 * t) else 0.1))
			end
		end
		-- heaps of cloud that roll off it as it rises and stay round its feet
		w.Show(S.puffs, shot >= 4 and shot <= 6)
		if shot == 4 then -- clouds lie round the upper end of each leg, where the rest of it would be
			for i, m in ipairs(S.puffs) do
				local a, q = 2.4 * i, LANDS[i % 3 + 1]
				m:PivotTo(w.Space * CF(INSIDE + q[2] + V(30 * math.sin(a), 92 + 5 * math.sin(1.3 * T + i) + 7 * (i % 2), 26 * math.cos(a) - 8)) * ANG(0, a, 0))
			end
		elseif shot == 5 or shot == 6 then
			local u = lift(T, K)
			for i, m in ipairs(S.puffs) do
				local a = 2 * PI * i / #S.puffs + 0.3 * math.sin(3 * i)
				local out = 26 + (30 + 9 * (i % 3)) * u
				local roll = 1 - (1 - span(T, K.rise - 0.1, K.rise + 1.2 + 0.1 * (i % 4))) ^ 2
				local x = out * math.sin(a)
				if math.cos(a) > 0 then -- (none before its legs)
					x = (if x < 0 then -1 else 1) * math.max(math.abs(x), 24 + 20 * u)
				end
				m:PivotTo(w.Space * CF(SITE + V(x, 17 * math.sin(PI * math.min(roll * 1.05, 1)) * (if math.cos(a) > 0.2 then 0.35 else 1) + 6 * roll, 0.8 * out * math.cos(a))) * ANG(0.8 * roll, a, 0))
			end
		end
		local a, b = S.clouds[1], S.clouds[2]
		if shot == 4 then
			a.Play(T, LANDS[1][3], INSIDE + LANDS[1][2], 26, 30)
			b.Play(T, LANDS[2][3], INSIDE + LANDS[2][2], 26, 30)
		elseif shot == 5 or shot == 6 then
			a.Play(T, K.rise - 0.05, SITE + V(0, 0, 8), 40, 58)
			b.Play(T, K.rise + 0.5, SITE + V(0, 0, 10), 58, 44)
		else
			a.Play(-9, 0, UP, 1, 1)
			b.Play(-9, 0, UP, 1, 1)
		end
		-- the sunrise behind its mane
		local up = if shot == 5 or shot == 6 then smooth(span(T, K.mane - 0.15, K.strike + 0.2)) else 0
		S.dawn.Show(0.95 * up)
		S.dawn2.Show(0.9 * up)
		S.dawn.Size(90 + 170 * up)
		S.dawn2.Size(140 + 330 * up)
		S.warm.Brightness = if shot == 3 then 1.4 * much elseif shot == 4 then 1.1 elseif shot >= 5 and shot < 7 then 1.2 * up else 0
		S.warm.Parent.CFrame = w.Space * CF(if shot == 4 then INSIDE + V(4, 40, 40) elseif shot == 3 then foot + UP * 16 else SITE + V(0, 66, 40))
		S.moon.Brightness = if shot == 1 or shot == 3 then 1.5 elseif shot == 5 then 1.2 else 0
		S.moon.Parent.CFrame = w.Space * CF(if shot == 5 then V(0, 46, 14) else V(-6, 42, 126))
		S.grains.Enabled = (shot == 3 or shot == 4) and not w.Calm
		S.grains.Parent.CFrame = w.Space * CF(if shot == 4 then INSIDE + V(4, 44, 20) else foot + UP * 34)
	end,

	Late = function(w, T, shot, K, lens)
		local S, boss = w.Set, w.boss
		-- its legs alone: in the light at the end of the stair, then right before us. A cloud of light lies where the rest of it would be
		local veil = 0
		if shot == 3 and T >= K.legs - 0.5 then
			boss.Only({ ShinFL = true, ShinFR = true })
			for i, name in { "FR", "FL" } do
				local t = T - K.legs - 0.36 * (i - 1)
				local at = way((STEPS - (if i == 1 then 2.5 else 0.5)) / STEPS)
				leg(w, name, at + V(0, -2.6 * Stage.Swing(t, 7, 3.4), 0), 120 * (1 - span(t, -0.5, 0) ^ 1.6), 1.45, -0.42)
			end
			veil = 0.95 * smooth(span(T, K.legs + 0.2, K.legs + 0.36))
			S.veilAt.CFrame = w.Space * CF(way((STEPS - 0.5) / STEPS) + V(-8, 27, 14)) -- (on the line from its upper end to the lens: that end is lost in the light)
			S.veil.Size(50)
			w.lit = { 0, 0, 0.9 }
		elseif shot == 4 then
			local seen = {}
			for i, q in LANDS do
				seen["Leg" .. q[1]], seen["Shin" .. q[1]] = true, true
			end
			boss.Only(seen)
			for i, q in LANDS do
				local t = T - q[3]
				local down = span(t, -0.62, 0)
				leg(w, q[1], INSIDE + q[2] + UP * (-3.4 * Stage.Swing(t, 8, 3)), 104 * (1 - down ^ 1.7), BIG, q[4], -7 * (1 - down))
			end
			veil = 0.9
			S.veilAt.CFrame = w.Space * CF(INSIDE + V(2, 104, -20))
			S.veil.Size(150)
			w.lit = { 0, 0, 0.95 }
			S.lamp.Parent.Position, S.lamp.Brightness = w.Space * (INSIDE + V(10, 26, 66)), 0.7
		end
		S.veil.Show(veil)
		-- rays of light go on where the rays of its mane end, and open with them
		for i, m in S.fan do
			local n, side = (i - 1) // 2 + 1, if i % 2 == 1 then "L" else "R"
			local f = if shot == 5 or shot == 6 then boss.frame["Ray" .. side .. n] else nil
			local open = smooth(span(T, K.mane + 0.07 * (5 - n) + 0.2, K.mane + 0.95 + 0.07 * (5 - n)))
			m.Show(if f then 0.62 * open * (1 - 0.4 * span(T, K.bolt + 0.3, K.roar)) else 0)
			if f and open > 0 then
				local a = rad(RAYS[n]) * (if side == "L" then 1 else -1)
				local out = V(-math.sin(a), math.cos(a), 0.3 * math.abs(math.sin(a)))
				local from, to = w.Space:PointToObjectSpace(f * (out * 24)), w.Space:PointToObjectSpace(f * (out * 185))
				m.x.Width0, m.x.Width1 = 7, 62
				m.At(from, to)
			end
		end
		if (shot == 5 or shot == 6) and boss.frame.Head then -- the glow of the sunrise stays behind its mane, then behind its head, for a lens that looks up
			local h = if shot == 6 then boss.frame.Head.Position else boss.Mark("Heart2")
			S.dawnAt.Position = h + (h - lens).Unit * (if shot == 6 then 64 else 48)
		end
		-- the light comes down into the gate on its head; its call: rings of light, and wind in our face
		local crown = if shot >= 5 and boss.frame.Head then w.Space:PointToObjectSpace(boss.Mark("Crown")) else UP
		local fall = if shot == 5 or shot == 6 then smooth(span(T, K.bolt - 0.12, K.bolt + 0.16)) * (1 - 0.55 * smooth(span(T, K.roar, K.roar + 0.5))) else 0
		S.second.At(T, crown, 26, fall, 330)
		local mouth = if shot == 6 and boss.frame.Jaw then w.Space:PointToObjectSpace(boss.Mark("Mouth")) else UP
		S.call.Play(if shot == 6 then T else -9, K.roar + 0.12, mouth, w.Space:PointToObjectSpace(lens))
		S.wind.Enabled = shot == 6 and T > K.roar + 0.08 and not w.Calm
		if shot == 6 then
			local p = w.Space * mouth
			S.wind.Parent.CFrame = CFrame.lookAt(p, lens) * ANG(-PI / 2, 0, 0) -- (particles leave along its top)
		end
	end,
})
