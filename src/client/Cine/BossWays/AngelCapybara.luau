--!nocheck
-- Cine/BossWays/AngelCapybara (docs/BOSS_REVEALS.md): the calm one. A sea of clouds at night, thunder far below. Its sign is a halo as wide as a square that stands on its edge in the
-- clouds; its twelve lights wake one after the other. 3 A feather as long as a boat sinks past the lens, and under the clouds something warm passes. 4 In that light a great wing draws
-- aside, and one kind eye looks at us. 5 It comes down with all its wings and lands, and the storm falls silent. 6 No stroke, no roar: its halo lights up, it lowers its head to us and opens
-- its six wings, and warm light fills the picture. Its home is a hall of clouds in gold light. Everything here is slow and soft: nothing strikes, nothing shakes.
-- Models: tools/art/boss_sets/AngelCapybara.py, skies: tools/boss_skies/AngelCapybara.py
local Flight = script.Parent.Parent.Parent:WaitForChild("Flight")
local FXKit = require(Flight:WaitForChild("FXKit"))
local Shine = require(Flight:WaitForChild("Shine"))
local Sets = require(script.Parent.Parent:WaitForChild("Sets"))
local Stage = require(script.Parent.Parent:WaitForChild("BossStage"))

local TX = FXKit.T
local V, CF, ANG, RGB, rad, PI = Vector3.new, CFrame.new, CFrame.Angles, Color3.fromRGB, math.rad, math.pi
local smooth, span, grey = Sets.Smooth, Sets.Span, Stage.Grey
local UP = Vector3.yAxis
local HIGH, INSIDE = Stage.HIGH, Stage.INSIDE

local LIGHT, WARM, PALE = RGB(255, 206, 96), RGB(255, 158, 58), RGB(255, 240, 208)
local NEON = RGB(174, 144, 104) -- the same gold as a neon part has to have it, or it turns white
local NIGHT, GOLD = RGB(92, 100, 158), RGB(255, 226, 190) -- the clouds of the storm, the clouds of its home
local PLACE = V(0, -5, -58) -- where it lands
local TURN = 28 -- degrees it stands turned to the picture's right: from straight before it the long head is a box, and its eyes sit at the sides
local STAND = V(12, 5.4, 40)
local EYES = { { 11, 22 }, { -9, 30 }, { 26, 20 }, { 0, 20 }, { -4, 30 }, { 12, 34 } } -- where the moon breaks through, painted 24 degrees over -Z
local SEA = { -- the sea of clouds: model, x, z, turn, how high its top lies
	{ "T32", -96, 20, 20, 3 }, { "T35", -150, -60, 200, 8 }, { "T38", 92, -10, 80, 2 }, { "T41", 150, -84, 310, 9 }, { "T33", 0, -40, 140, -2 }, { "T36", -56, -96, 30, 5 }, { "T43", 62, -110, 250, 6 },
	{ "T34", -210, -170, 90, 16 }, { "T37", -110, -190, 160, 12 }, { "T40", 0, -170, 10, 7 }, { "T42", 110, -200, 70, 13 }, { "T44", 214, -170, 200, 18 }, { "T39", -300, -300, 0, 34 }, { "T32", -170, -320, 45, 26 },
	{ "T35", -50, -310, 120, 20 }, { "T38", 70, -330, 220, 24 }, { "T41", 190, -310, 330, 30 }, { "T33", 310, -290, 100, 40 }, { "T36", -60, 84, 300, -4 }, { "T43", 64, 70, 20, -5 }, { "T34", 4, 40, 200, -3 },
	{ "T37", -130, 110, 60, -3 }, { "T40", 140, 90, 10, -2 }, { "T42", -10, 128, 170, -6 },
}
local UNDER = { { -70, -20, -60 }, { 20, -16, -130 }, { 74, -14, -70 }, { 10, -22, -30 } } -- where something warm passes under the clouds in 3, one after the other
local BOLTS = { { -230, -30, -330 }, { 180, -26, -380 }, { -60, -34, -420 } } -- thunder far below: it only glows

-- a wing about its hinge, degrees: up = its tip rises, fore = it swings to the front
local function wing(side, up, fore)
	local s = if side == "L" then 1 else -1
	return ANG(0, rad(-s * fore), rad(-s * up))
end

local function build(w, S, home)
	S.sea = {}
	for i, q in SEA do
		if not S.few or i % 5 ~= 0 then
			local c = w.Cloud(q[1], CF(), 1.12, NIGHT)
			c.CFrame = w.Space * CF(q[2], q[5] - 0.5 * c.Size.Y, q[3]) * ANG(0, rad(q[4]), 0)
			table.insert(S.sea, c)
			table.insert(S.out, c)
		end
	end
	S.ledge = w.Prop("AngelCapybaraStep", CF(STAND) * ANG(0, 0.3, 0)) -- where he stands
	table.insert(S.out, S.ledge)
	local plain = Instance.new("Part")
	plain.Name, plain.Size, plain.CFrame, plain.Color, plain.Material = "Plain", V(2040, 1, 2040), w.Space * CF(0, -44, -500), RGB(44, 50, 100), Enum.Material.SmoothPlastic
	plain.Anchored, plain.CanCollide, plain.CanQuery, plain.CanTouch, plain.CastShadow, plain.Parent = true, false, false, false, false, w.Folder
	table.insert(S.out, plain)
	S.feather = w.Prop("AngelCapybaraFeather", CF(), 0.9)
	S.glint = w.Light(60) -- on the feather: it hangs between the lens and the moon
	S.glint.Color = RGB(255, 236, 206)
	S.small = {} -- small ones that come off its wings
	for i = 1, if S.few then 3 else 6 do
		S.small[i] = w.Prop("AngelCapybaraFeather", CF(), 0.16 + 0.03 * (i % 3))
	end
	-- warm light under the clouds, and the thunder
	S.under, S.thunder, w.under = {}, {}, {}
	for i, q in UNDER do
		local l = w.Light(60)
		l.Color, l.Parent.CFrame = WARM, w.Space * CF(q[1], q[2] + 24, q[3])
		local b = w.Light(0).Parent
		b.CFrame = w.Space * CF(q[1], q[2] + 16, q[3])
		S.under[i] = { l = l, h = Shine.Halo(b, { Color = WARM, Size = 150, Alpha = 0.8 }) }
	end
	for i, q in BOLTS do
		local b = w.Light(0).Parent
		b.CFrame = w.Space * CF(q[1], q[2], q[3])
		S.thunder[i] = Shine.Halo(b, { Color = RGB(196, 210, 255), Size = 260, Alpha = 0.5 })
	end
	-- 4: the inside of a lit cloud
	S.veils = {}
	for i = 1, if S.few then 3 else 5 do
		S.veils[i] = Stage.Mist(w, { High = 46 + 12 * i, Color = if i % 2 == 0 then RGB(226, 186, 140) else RGB(206, 146, 84), Speed = 0.05 * (if i % 2 == 0 then 1 else -1), Tex = "vfx_fog", Tile = 170, Glow = 0.1 })
		local z = 6 - 24 * i
		S.veils[i].At(INSIDE + V(-150, -26 + 11 * i, z), INSIDE + V(150, -34 + 13 * i, z - 8))
	end
	local glow = w.Light(0).Parent
	glow.CFrame = w.Space * CF(INSIDE + V(26, 34, -150))
	S.glow = Shine.Halo(glow, { Color = RGB(255, 190, 96), Size = 300, Alpha = 0.8 })
	S.ground = Stage.Foam(w, { Color = PALE, Alpha = 0.9 })
	S.puff = Stage.Splash(w, if S.few then 6 else 10, { Color = RGB(206, 210, 240) })
	local heart = w.Light(0).Parent
	S.heartAt, S.flood = heart, Shine.Halo(heart, { Color = RGB(255, 236, 190), Size = 60, Alpha = 1 })
	-- its home
	Sets.Paint(Sets.Parts(home("AngelCapybaraFloor", CF()), "GlowRing"), NEON)
	local window = home("AngelCapybaraSign", CF(0, -62, -86), 3) -- the same halo as a window behind it
	Sets.Paint(Sets.Parts(window, "GlowS"), NEON)
	for _, q in { { 128, 22, 1 }, { 122, -44, 1 }, { 104, -104, 1 }, { 172, -30, 1.15 } } do
		for _, side in { -1, 1 } do
			Sets.Paint(Sets.Parts(home("AngelCapybaraPillar", CF(q[1] * side, 0, q[2]), q[3]), "GlowBand"), NEON)
		end
	end
	home("AngelCapybaraStep", CF(-27, 27.5, 72) * ANG(0, 0.4, 0))
	for i, q in { { "T32", -196, -60, 30 }, { "T35", 200, -80, 120 }, { "T38", -150, -170, 200 }, { "T41", 150, -176, 10 }, { "T33", -40, -230, 90 }, { "T36", 70, -240, 250 }, { "T43", -230, 60, 300 }, { "T34", 236, 40, 60 }, { "T40", -110, -260, 0 }, { "T42", 20, -300, 140 } } do
		local c = w.Cloud(q[1], CF(), 1.3, GOLD)
		c.CFrame = w.Space * CF(HIGH + V(q[2], (if i < 7 then 26 else 46) - 0.5 * c.Size.Y, q[3])) * ANG(0, rad(q[4]), 0)
		table.insert(S.home, c)
	end
	S.motes = w.Emitter(CF(HIGH + V(0, 50, 10)), V(190, 100, 150), { tex = TX.twinkle or TX.glow, book = if TX.twinkle then "loop" else nil, rate = 26, life = NumberRange.new(1.6, 3), size = FXKit.seq({ 0, 4, 0 }, 2), alpha = FXKit.fade(0, 0.2, 0.7),
		speed = NumberRange.new(0.5, 2), color = ColorSequence.new(PALE), light = 1 })
end

-- it comes down out of the picture's top, slower and slower, and sinks a little into the clouds as it lands
local function root(T, shot, K)
	local u = span(T, K.rise - 0.1, K.land)
	local high = if shot == 5 then 104 * (1 - u) ^ 1.8 - 3 * math.sin(PI * span(T, K.land, K.land + 0.5)) else 0
	return CF(PLACE + UP * high) * ANG(0, PI + rad(TURN), 0)
end

return Stage.New({
	Id = "AngelCapybara",
	Gentle = true, Chance = "LIMITED",
	Light = LIGHT, High = RGB(170, 180, 255), Pale = PALE, LampMuch = 0.6, EyeLight = RGB(255, 206, 120), LampColor = RGB(255, 226, 184), White = RGB(255, 246, 222), Dark = RGB(20, 24, 62), Dead = 0.12,
	Burn = 0.58, Dim = { 0.35, 0.6 },
	-- its own seconds: the feather sinks, the wing draws aside, it touches the clouds
	Times = { feather = 4.2, under = 4.7, aside = 6.75, land = 8.6, roar = 9.45 },
	Quiet = 8.6,
	Stills = { 1.6, 3.9, 5.3, 7.6, 8.75, 10.2, 13 },
	Sign = { At = V(0, -13, 0), Fire = V(0, 36, 6), Behind = V(0, 0, -40), Tint = RGB(214, 206, 214), Sleep = { RGB(56, 50, 66), RGB(56, 50, 66) } },
	Stand = STAND,
	Sky = { "122018240748734", "111694312240926", "129417662084148", "92173168214102", "83778122793389", "114397653351622" }, -- Bk Dn Ft Lf Rt Up
	GreySky = { "94817798661626", "133105673881571", "89677657158959", "73507137103989", "123799434448899", "122725264039442" },
	HomeSky = { "80582195367266", "106090668384890", "102386003683598", "105114603282393", "125122458428839", "137350055598012" },
	EyeAt = function(T, shot)
		return Stage.Toward(EYES[shot][1] + 0.5 * T, EYES[shot][2] + 16)
	end,
	SkyTurn = function(_, T, shot)
		local q = EYES[shot]
		return ANG(0, -rad(q[1] + 0.5 * T), 0) * ANG(rad(q[2] - 24), 0, 0)
	end,
	Suns = { { 15.2, -24, 1.3 }, { 15.2, -24, 1.3 }, { 15.2, -24, 1.4 }, { 14.2, 50, 1.7 }, { 10, 83, 2.2 }, { 10, 83, 2.2 } },
	Storm = { ClockTime = 15.2, Brightness = 1.4, ExposureCompensation = 0, FogEnd = 9000, Ambient = RGB(84, 88, 146), OutdoorAmbient = RGB(96, 100, 162), AtmosphereDensity = 0.3, AtmosphereColor = RGB(150, 160, 214), AtmosphereDecay = RGB(86, 92, 160) },
	Hall = { ClockTime = 13, Brightness = 2, ExposureCompensation = 0, FogEnd = 9000, Ambient = RGB(150, 128, 130), OutdoorAmbient = RGB(168, 142, 138), AtmosphereDensity = 0.24, AtmosphereColor = RGB(255, 224, 180), AtmosphereDecay = RGB(226, 160, 130) },
	Mist = RGB(140, 150, 206), MistMuch = 0.4, MistSpeed = 12, ShaftColor = RGB(255, 230, 186), ShaftMuch = 0.55, Wind = V(26, -10, 0),
	Floaters = { Color = PALE, Rise = 0.5 },
	Grade = { Tint = RGB(255, 250, 244), Contrast = 0.12, Saturation = -0.08, Brightness = -0.03, In = 0.05 },
	HomeGrade = { Tint = RGB(255, 248, 238), Contrast = 0.1, Saturation = 0.06, In = 0.05 },
	Air = function()
		return { tex = TX.line or TX.streak, Box = V(150, 60, 120), rate = 40, life = NumberRange.new(0.6, 0.9), size = FXKit.seq({ 1.4, 2.2 }, 0.5), alpha = FXKit.fade(0.6, 0.15, 0.7), speed = NumberRange.new(1, 3), accel = V(90, -30, 20),
			orient = Enum.ParticleOrientation.VelocityParallel, light = 0.3, color = ColorSequence.new(RGB(214, 222, 255)) }
	end,
	Build = build,
	Sounds = { cue = "CueWonder", wake = "HarpGliss", light = "WhooshLow", home = "BedOlympus" },

	Rim = "Mane", RimWide = 0.9, EyeSize = 7,
	Lens = { From = V(-6, 34, 40), To = V(-2, 34, 26), Mm = { 24, 21 }, Sky = 2 },
	Home = { At = V(0, 0, -6), Turn = TURN, Him = V(-27, 27.5, 72), HimTurn = -16, Cam = { V(6, 38, 104), V(0, 40, 116) }, Look = { V(0, 74, 4), V(0, 78, 4) } },
	Poses = { -- (the head a little less turned than the body)
		rise = { Body = { -4 }, Head = { 4, -6 } },
		struck = { Body = { -4 }, Head = { 2, -6 }, Jaw = { 10 } },
		roar = { Body = { 6 }, Head = { 16, -6, 10 }, Jaw = { 3 } },
		home = { Body = { 0 }, Head = { 3, -6, 3 }, Jaw = { 3 } },
	},
	Breath = function(m)
		local b = m.breath
		return { Body = { 0.6 * b }, Head = { -1.2 * b, 0, if m.home then 2.5 * math.sin(0.8 * m.T) else 0 }, EarL = { 0, 0, 5 * math.max(math.sin(2.3 * m.T), 0) }, EarR = { 0, 0, -5 * math.max(math.sin(2.3 * m.T + 1), 0) }, Mane = { 0, 1.2 * b } }
	end,
	Root = function(_, T, shot, K)
		return root(T, shot, K)
	end,
	Limbs = function(w, T, shot, K, turns) -- its wings, and the halo that finds its place over its head
		local beat = if w.Calm then 0 else math.sin(1.5 * T)
		local open, lift, fore = 1, 0, 0 -- how far they are spread, how high their tips are, how far they swing to the front
		if shot == 5 then
			local down = 1 - span(T, K.land - 0.1, K.land + 0.35)
			lift, fore = 24 * math.sin(7.2 * (T - K.rise)) * down + 6 * down, 10 * math.cos(7.2 * (T - K.rise)) * down
			open = 0.55 + 0.45 * down
		elseif shot == 6 then
			open = 0.55 + 0.5 * smooth(span(T, K.roar - 0.05, K.gulp + 0.35))
		end
		for _, side in { "L", "R" } do
			for i, name in { "Wing" .. side, "Wing2" .. side, "Wing3" .. side } do
				local shut = 1 - open
				turns[name] = wing(side, ({ 26, 34, 30 })[i] * shut + lift * ({ 1, 0.8, 0.5 })[i] + 1.8 * beat * (1 - 0.3 * i), ({ -34, -40, -44 })[i] * shut + fore)
			end
		end
		local up = if shot == 5 then 46 else 46 * (1 - smooth(span(T, K.strike - 0.05, K.bolt + 0.35)))
		turns.Halo = CF(0, if shot == 7 then 1.5 * beat else up, 0) * ANG(0, 0.25 * T, 0)
	end,

	Shots = function(w, K)
		return {
			-- wide, low over the clouds: the halo in them, he before it; close under it, its lights wake
			{ Cam = { V(-38, 11, 178), V(-24, 11, 142) }, Look = { V(9, 40, 0), V(6, 38, 0) }, Mm = { 21, 21.5 }, Hand = 0.1, Ease = "Out" },
			{ Cam = { V(20, 9, 92), V(17, 9.4, 84) }, Look = { V(0, 37, 0), V(0, 39, 0) }, Mm = { 20, 21 }, Hand = 0.1 },
			-- the feather sinks past; behind it the clouds light up from inside
			{ Cam = { V(-46, 14, 112), V(-38, 13, 104) }, Look = { V(14, 34, -20), V(18, 30, -20) }, Mm = { 20, 20.5 }, Hand = 0.12, Ease = "Out" },
			-- in the light: a wing draws aside, and it looks at us
			{ Cam = { INSIDE + V(-4, 0, 40), INSIDE + V(-2, 0, 30) }, Look = { INSIDE + V(2, 3, -30), INSIDE + V(4, 2, -30) }, Mm = { 22, 24 }, Hand = 0.1, Ease = "Out" },
			{ Cam = { V(-12, 26, 78), V(-10, 30, 70) }, Look = { V(0, 66, -58), V(0, 40, -58) }, Mm = { 20, 20 }, Hand = 0.12, Ease = "InOut" },
		}
	end,

	Cues = function(w, K, cue, sound)
		sound(K.wake + 0.35, "HarpNote", 0.35, 0.8)
		sound(K.feather, "WingSoft", 0.35, 0.6)
		for i = 1, #UNDER do
			sound(K.under + 0.32 * (i - 1), "HarpNote", 0.25, 0.7 + 0.08 * i)
		end
		sound(K.aside - 0.05, "WingUnfurl", 0.45, 0.6)
		for i = 0, 1 do
			sound(K.rise + 0.05 + 0.42 * i, "WingFlapBig", 0.4, 0.6)
		end
		sound(K.land, "SnowBurst", 0.35, 0.5)
		sound(K.land + 0.1, "BedSky", 0.4) -- the storm falls silent
		sound(K.bolt, "HarpGliss", 0.4, 0.7)
		sound(K.roar, "WingUnfurl", 0.45, 0.5)
		sound(K.roar + 0.1, "ChoirSwell", 0.45, 1)
	end,

	Him = function(w, T, shot, K)
		if shot == 3 then
			return nil, V(-10, 60 - 40 * span(T, K.feather, K.feather + 1.9), 60)
		elseif shot >= 5 then
			return nil, PLACE + V(0, 70, 0)
		end
		return nil
	end,
	Track = { { 0, "bossSmall", 0.01 }, { 6.7, "bossAwe", 0.1 } },

	Step = function(w, T, shot, K)
		local S = w.Set
		S.motes.Enabled = shot == 7 and not w.Calm
		-- its lights wake from the foot up both sides
		for i = 1, 12 do
			local far = math.min(i - 1, 13 - i) / 6 -- 0 at its foot, 1 at the top
			local k = smooth(span(T, K.wake + 0.62 * far, K.wake + 0.62 * far + 0.3)) * w.beat
			for _, p in S.signLit do
				if p.Name:find(string.format("GlowS%02d", i), 1, true) then
					p.Color = RGB(56, 50, 66):Lerp(NEON, k)
				end
			end
		end
		for i, h in S.thunder do
			local k = if w.Calm then 0.2 else math.max(math.noise(1.7 * T, 9.3 * i) * 2.4 - 0.5, 0)
			h.Show(if shot <= 3 then 0.8 * k else 0)
		end
		for i, q in S.under do
			local u = span(T, K.under + 0.32 * (i - 1), K.under + 0.32 * (i - 1) + 0.9)
			local k = if shot == 3 then math.sin(PI * math.min(u, 1) ^ 0.7) else 0
			q.l.Brightness = 2.4 * k
			q.h.Show(k)
			w.under[i] = k
		end
		if shot == 3 then -- and the clouds themselves take its colour
			for _, c in S.sea do
				local p = w.Space:PointToObjectSpace(c.Position)
				local much = 0
				for i, q in UNDER do
					much = math.max(much, w.under[i] * math.clamp(1.5 - V(p.X - q[1], 0, p.Z - q[3]).Magnitude / 70, 0, 1))
				end
				c.Color = NIGHT:Lerp(RGB(255, 176, 92), 0.85 * much)
			end
		end
		-- the feather: it swings to one side and to the other, and turns
		w.Show({ S.feather }, shot == 3)
		if shot == 3 then
			local t = T - K.feather
			local s = math.sin(2.1 * t + 0.5)
			local p = V(-24 + 13 * s, 52 - 20 * t - 3 * math.abs(s), 60 + 2 * t)
			S.feather:PivotTo(w.Space * CF(p) * ANG(1.15 + 0.3 * s, 0, 0) * ANG(0, 1.1 + 0.3 * t, 0.35 * math.cos(2.1 * t + 0.5)))
			S.glint.Parent.Position = w.Space * (p + V(-6, 8, 26))
		end
		if shot == 5 or shot == 6 then -- warm, before its face as it comes down and as it lowers its head
			S.glint.Parent.Position = (w.Space * root(T, shot, K) * CF(8, if shot == 5 then 66 else 54, if shot == 5 then -64 else -54)).Position
		end
		S.glint.Color = if shot == 6 then RGB(255, 214, 160) else RGB(255, 236, 206)
		S.glint.Brightness = if shot == 3 then 1.6 elseif shot == 5 then 1.1 elseif shot == 6 then 0.5 else 0
		for i, m in S.small do
			local t = T - K.land + 0.9 - 0.13 * i
			local on = (shot == 5 or shot == 6) and t > 0
			w.Show({ m }, on)
			if on then
				local s = math.sin(1.9 * t + 2 * i)
				m:PivotTo(w.Space * CF(PLACE + V((if i % 2 == 0 then 1 else -1) * (22 + 7 * i) + 5 * s, 74 - 13 * t - 4 * i, 40 + 5 * (i % 3))) * ANG(1.1 + 0.4 * s, 0, 0) * ANG(0, i + 0.8 * t, 0.5 * math.cos(1.9 * t + 2 * i)))
			end
		end
		for i, v in S.veils do
			v.Show(if shot == 4 then ({ 0.2, 0.4, 0.6, 0.7, 0.8 })[i] else 0)
		end
		S.glow.Show(if shot == 4 then 0.6 else 0)
		-- it lands: the clouds give way in a ring
		local on = shot == 5 or shot == 6
		S.puff.Play(if on then T else -9, K.land - 0.12, PLACE + V(0, 4, 0), 52, 44)
		S.ground.Play(if on then T else -9, K.land - 0.08, V(0, 9, PLACE.Z), 30, 150, 2.4)
	end,

	Late = function(w, T, shot, K, lens)
		local S, boss = w.Set, w.boss
		if shot == 4 then
			local u = smooth(span(T, K.aside, K.aside + 0.8))
			local turns = { Head = Stage.Turn({ 4, 0, 6 }), WingR = wing("R", -26 - 6 * u, 86 - 106 * u), Wing2R = wing("R", 4, 74 - 88 * u) }
			boss.Only(true)
			boss.Stand(w.Space * CF(INSIDE + V(10, -56, -34)) * ANG(0, PI + 0.62, 0), turns)
			w.lit = { 1, 0.7, 0.8 }
			S.lamp.Parent.Position, S.lamp.Brightness = w.Space * (INSIDE + V(-14, 14, 12)), 0.9
		end
		-- warm light out of its heart fills the picture
		local u = if shot == 6 then span(T, K.gulp + 0.05, K.home) else 0
		S.flood.Show(if u > 0 then 0.15 + 0.85 * u else 0)
		if u > 0 then
			S.heartAt.Position = w.Space * (PLACE + V(0, 40, 24))
			S.flood.Size(60 + 420 * u ^ 1.6)
		end
	end,
})
