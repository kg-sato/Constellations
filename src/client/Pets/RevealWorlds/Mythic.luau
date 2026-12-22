--!strict
-- Mythic: the eclipse. The cloud comes apart softly and it is a bright day: that was all? Then a black moon slides over the
-- sun, and in one second the day goes black and red. A corona burns round it, the plain cracks open in fire, thorns of rock
-- stand up. Before the disc something black comes down and opens two wings of fire, two hundred studs from tip to tip; one beat
-- of them drives a storm of embers over the plain, and out of it the pet falls to the player's side.
local Kit = require(script.Parent:WaitForChild("RareWorldKit")) :: any
local Hero = require(script.Parent:WaitForChild("HeroShots")) :: any
local FXKit = Kit.FX
local T = FXKit.T
local V = Vector3.new
local RGB = Color3.fromRGB

local PLAN = Kit.Plan({
	{ "calm", 2.0, 0.9 },
	{ "eclipse", 2.2, 1.5 },
	{ "corona", 1.7 },
	{ "face", 0.9 },
	{ "descend", 2.0 },
	{ "wings", 3.0, 2.3 },
	{ "tiny", 1.7 },
	{ "fall", 1.3, 1.1 },
	{ "hero", 1.9, 1.5 },
	{ "two", 2.5, 2.2 },
})
local AT = PLAN.At
local DARK = AT.eclipse + 1.25 -- the disc is whole
local SPREAD = AT.wings + 1.05 -- the wings are open
local BEAT = AT.wings + 2.05 -- the one beat
local LAND = AT.fall + 0.72
local SUN = V(0, 322, -660)
local SHADE = V(0, 9, -236) -- where the black thing hangs, its feet: under the black sun, before the glow of the horizon
local WHITE, FIRE, GOLD, BLOOD = Color3.new(1, 1, 1), RGB(255, 96, 34), RGB(255, 196, 92), RGB(226, 24, 34)
local DAY = { ClockTime = 11.5, Brightness = 2, Ambient = RGB(94, 102, 118), OutdoorAmbient = RGB(122, 132, 152), AtmosphereDensity = 0.14, AtmosphereColor = RGB(200, 224, 255), AtmosphereDecay = RGB(130, 160, 210), Haze = 0.5 }
-- while the moon comes over there is no haze: the day's blue one lay on it and on the hills until the new sky was in
local TOTAL = { ClockTime = 12, Brightness = 0.6, Ambient = RGB(70, 22, 24), OutdoorAmbient = RGB(118, 36, 34), AtmosphereDensity = 0, Haze = 0, Glare = 0 }
local NIGHT = { ClockTime = 12, Brightness = 0.6, Ambient = RGB(70, 22, 24), OutdoorAmbient = RGB(118, 36, 34), AtmosphereDensity = 0.24, AtmosphereColor = RGB(150, 36, 30), AtmosphereDecay = RGB(90, 14, 18), Haze = 1.2, Glare = 0 }
local EMBER = { Brightness = 1.35, Ambient = RGB(118, 70, 66), OutdoorAmbient = RGB(168, 98, 86) }

local World = { Length = PLAN.Length, Short = PLAN.Short, Settle = AT.two, SettleShort = PLAN.AtShort.two }

-- one wing: an arm of fire from the shoulder (0) over the elbow to the wrist (1), and the plumes on it, from the tip inward:
-- piece, scale, where on the arm it grows, how far it points up when the wing is open (degrees). The first two are the arm
local PLUMES = {
	{ "PlumeShort", 0.62, 0, 40 }, { "PlumeShort", 0.6, 0.5, 26 },
	{ "PlumeLong", 0.84, 1, 60 }, { "PlumeLong", 0.92, 1, 43 }, { "PlumeLong", 0.92, 0.97, 27 }, { "PlumeLong", 0.88, 0.92, 12 }, { "PlumeLong", 0.8, 0.84, -3 },
	{ "PlumeMid", 0.98, 0.72, -18 }, { "PlumeMid", 0.88, 0.58, -32 }, { "PlumeMid", 0.76, 0.43, -45 }, { "PlumeShort", 1.06, 0.28, -57 }, { "PlumeShort", 0.9, 0.13, -68 },
}
local THORNS = { { -54, -36, 0.42, 0.3 }, { 58, -44, 0.46, 2.4 }, { -74, -16, 0.62, 0.9 }, { 80, -26, 0.76, 2.9 }, { -112, -74, 1, 0.2 }, { 124, -88, 1.15, 3.4 }, { -158, -150, 1.3, 1.2 }, { 166, -172, 1.4, 2 } }

-- a point of the wing's arm, `side` -1 or 1, turned up by `lift` about the shoulder and drawn out to `e` of its length
local function armAt(side: number, t: number, lift: number, e: number): Vector3
	local x, y = 38 * t * e, (31 * t - 7 * t * t) * e
	local c, s = math.cos(lift), math.sin(lift)
	return V(side * (6 + x * c - y * s), 27 + x * s + y * c, -4 - 4 * t)
end

function World.Prepare(env: any)
	local set = Kit.Set(env, "Mythic")
	local r: any = { set = set, plumes = {}, thorns = {} }
	env.Rare = r
	r.moon = set:Piece("Moon", { Scale = 1.12, Material = Enum.Material.Neon }) -- its colour is its own whatever the sky throws on it: a lit one stays pale until the new sky is in
	r.inner = set:Piece("CoronaIn", { Scale = 1.12, Color = GOLD })
	r.outer = set:Piece("CoronaOut", { Scale = 1.12 })
	r.cracks = { set:Piece("CracksIn", {}), set:Piece("Cracks", {}) }
	for _, side in { -1, 1 } do
		for i, c in PLUMES do
			if not (env.Phone and (i == 4 or i == 7 or i == 10)) then
				table.insert(r.plumes, { p = set:Piece(c[1], { Scale = c[2] :: number, Color = RGB(255, 206, 138) }), side = side, i = i, t = c[3] :: number, open = math.rad(c[4] :: number) })
			end
		end
	end
	for i, c in THORNS do
		if not (env.Phone and i > 2 and i < 5) then
			table.insert(r.thorns, { p = set:Piece("Thorn", { Scale = c[3] }), cf = CFrame.new(c[1], -3, c[2]) * CFrame.Angles(0, c[4], 0), high = 92 * c[3], at = AT.corona + 0.15 + 0.004 * V(c[1], 0, c[2]).Magnitude })
		end
	end
	r.twin = env.Twin(46 / env.PetSize.Y, true)
	r.lamp = set:Lamp(26, FIRE, 0)
	r.key = set:Lamp(16, RGB(196, 226, 255), 0) -- white light on the pet, or the fire turns a blue one green
	-- the sun of the false day
	r.sun = Hero.Glow(set, T.flare, RGB(255, 244, 208), 3)
	r.gem = Hero.Glow(set, T.flare, RGB(255, 236, 200), 4) -- the last bead of the sun at the moon's edge
	r.haze = Hero.Glow(set, T.glow, FIRE, 1.5) -- the glow of the corona in the air
	set:Burst("Beat", { -- the storm of embers one wingbeat throws over the plain
		{ n = 70, spec = { tex = T.ember, life = NumberRange.new(1, 2.4), size = FXKit.seq({ 3.4, 2.2, 0 }), alpha = FXKit.fade(0, 0.05, 0.5), speed = NumberRange.new(110, 300), drag = 0.7, accel = V(0, 6, 0), spread = Vector2.new(46, 16), dir = Enum.NormalId.Back, color = FXKit.cs(WHITE, GOLD, FIRE), brightness = 2.6 } },
		{ n = 20, spec = { tex = T.smoke, book = "once", life = NumberRange.new(1.2, 2), size = FXKit.seq({ 20, 60, 76 }), alpha = FXKit.fade(0.4, 0.06, 0.5), speed = NumberRange.new(90, 220), drag = 1, spread = Vector2.new(52, 12), dir = Enum.NormalId.Back, color = FXKit.cs(GOLD, FIRE, BLOOD), light = 0.6, influence = 0.2 } },
	})
	set:Burst("Land", {
		{ n = 18, spec = { tex = T.flame, book = "loop", life = NumberRange.new(0.5, 1), size = FXKit.seq({ 1.8, 3.4, 0 }), alpha = FXKit.fade(0.1, 0.1, 0.45), speed = NumberRange.new(16, 40), drag = 2.4, accel = V(0, 12, 0), spread = Vector2.new(80, 80), color = FXKit.cs(GOLD, FIRE, BLOOD), light = 0.3, rot = NumberRange.new(-20, 20) } }, -- they must not burn to one white patch before the pet
		{ n = 44, spec = { tex = T.ember, life = NumberRange.new(0.8, 1.8), size = FXKit.seq({ 0.9, 0.6, 0 }), alpha = FXKit.fade(0, 0.05, 0.5), speed = NumberRange.new(20, 60), drag = 1.8, accel = V(0, -14, 0), color = FXKit.cs(WHITE, GOLD, FIRE), brightness = 2.6 } },
		{ n = 1, flash = true, spec = { tex = T.flare, life = NumberRange.new(0.35), size = FXKit.seq({ 8, 24, 12 }), alpha = FXKit.fade(0.2, 0.08, 0.5), color = FXKit.hot(FIRE) } },
	})
	r.fires = {}
	for i = 1, 2 do -- the flame that runs along each wing
		r.fires[i] = set:Stream("WingFire", V(120, 30, 6), { tex = T.flame, book = "loop", life = NumberRange.new(0.6, 1.1), size = FXKit.seq({ 12, 20, 0 }), alpha = FXKit.fade(0.1, 0.12, 0.5), speed = NumberRange.new(8, 26), accel = V(0, 18, 0), spread = Vector2.new(24, 24), rot = NumberRange.new(-18, 18), color = FXKit.cs(WHITE, GOLD, FIRE), brightness = 1.7, shape = Enum.ParticleEmitterShape.Box })
	end
	r.embers = set:Stream("Embers", V(90, 12, 80), { tex = T.ember, life = NumberRange.new(2, 4), size = FXKit.seq({ 0.5, 0.36, 0 }), alpha = FXKit.fade(0, 0.1, 0.5), speed = NumberRange.new(1, 4), accel = V(2.4, 3.4, 1), color = FXKit.cs(GOLD, FIRE), brightness = 2.4, shape = Enum.ParticleEmitterShape.Box })
	r.trail = set:Stream("Comet", V(1.6, 1.6, 1.6), { tex = T.flame, book = "loop", life = NumberRange.new(0.35, 0.6), size = FXKit.seq({ 3.4, 2.4, 0 }), alpha = FXKit.fade(0, 0.05, 0.4), speed = NumberRange.new(1, 5), rot = NumberRange.new(-30, 30), color = FXKit.cs(WHITE, GOLD, FIRE), brightness = 2 })
	env.Set.Preload({ "Morning", "Crimson" })
end

function World.Film(env: any, short: boolean)
	local A, C, P = env.Marks.Avatar, env.Marks.Cloud, env.Marks.Pet
	local set, r, S = env.Rare.set, env.Rare, env.Set
	local h0, hl = Kit.Hero(env, 15, -1, 26, 0.42)
	local h1 = Kit.Hero(env, 4, 0.5, 26, 0.5)
	local t0, tl = Kit.Two(env, -12, 0, 26, 1.24)
	local t1 = Kit.Two(env, -4, 1.5, 26, 1.16)
	local f0, fl = Kit.Face(env, V(-3.6, -0.6, -8.6), 66, 0.78, V(0, -0.1, 0))
	local f1 = Kit.Face(env, V(-2.5, -0.4, -7.4), 78, 1.05)
	local look = function()
		return r.shadeAt or V(0, 90, -300)
	end
	return PLAN:Film(env, short, {
		Cards = "hero",
		Shots = {
			calm = { Grade = { Contrast = 0.06, Saturation = 0.04, In = 0.9 }, Mm = { 40, 30 }, Hand = 0.15, Ease = "InOut", Cam = { V(5.5, 2.2, 14), V(4.5, 3, 20) }, Look = { V(-2.4, 2.8, 0), V(-1.6, 5.4, -10) } },
			eclipse = { Mm = { 24, 21 }, Hand = 0.3, Cam = { V(-14, 1.6, 18), V(-13, 1.9, 22), V(-12, 2.4, 29) }, Look = { V(-2, 74, -200), V(0, 86, -200) } },
			corona = { Mm = 23, Hand = 0.25, Cam = { V(15, 1.8, 28), V(6, 2.5, 30) }, Look = { V(-6, 32, -80), V(-2, 42, -90) } },
			face = { Mm = { 66, 78 }, Hand = 0.3, Soft = 0.4, Cam = { f0, f1 }, Look = fl },
			descend = { Mm = { 28, 38 }, Hand = 0.2, Cam = { V(-15.6, 1.5, 19), V(-14.4, 1.8, 16) }, Look = { V(4, 146, -300), V(2, 60, -236) } },
			wings = { Mm = { 32, 20 }, Hand = 0.35, Cam = { V(3, 5.5, 22), V(2, 9, 35), V(0, 15, 54) }, Look = { V(0, 52, -236), V(0, 54, -236), V(0, 80, -236) } },
			tiny = { Mm = 20, Hand = 0.15, Cam = { V(-30, 20, 118), V(-44, 30, 160) }, Look = { V(0, 56, -160), V(0, 62, -200) } },
			fall = { Mm = { 34, 28 }, Hand = 0.8, Soft = 0.06, Cam = { V(7.6, 1.1, 15), V(8.4, 1.6, 19) }, Look = { V(0, 9, -10), V(-0.8, 3, 0) } },
			hero = { Mm = 26, Hand = 0.1, Ease = "Out", Cam = { h0, h1 }, Look = hl + V(0, 0.35, 0) },
			two = { Mm = 26, Hand = 0.08, Ease = "Out", Cam = { t0, t1 }, Look = tl + V(0, 0.3, 0) },
		},
		Slow = { { "eclipse", 1.2, Speed = 0.3, For = 0.6, In = 0.08, Out = 0.08 }, { "wings", 0.72, Speed = 0.22, For = 1.5, In = 0.14, Out = 0.08 }, { "fall", 0.5, Speed = 0.35, For = 0.35, In = 0.05, Out = 0.05 } },
		Cues = {
			{ "calm", 0, Act = { "hush", 0.2 }, Gaze = function()
				return C
			end, Do = function()
				env.AvatarAt(CFrame.lookAt(A, V(0, 0, -6)))
				env.Plain.Rain(0)
				-- the sun painted on it goes behind the camera: the one that dies is ours. (The engine shows a new sky, and its light, a
				-- quarter of a second late: as the cloud bursts)
				env.Sky("Morning", V(0, 180, 0))
			end },
			{ "calm", 0.25, Light = { DAY, 0.9 }, Sfx = "WhooshLow", Opts = { Volume = 0.6 } },
			{ "calm", 0.3, Do = function()
				env.Cloud.Hide()
			end, Act = { "awe", 0.5 }, Gaze = V(6, 6, -20) },
			{ "calm", 0.3, Loose = true, Sfx = "RevealPop", Opts = { Volume = 0.5 }, Flash = { WHITE, 0.2 }, Do = function()
				env.Cloud.Pop(1)
			end },
			{ "calm", 0.35, Sfx = "BedSky" },
			{ "calm", 1.15, Act = { "laugh", 0.35 }, Gaze = Kit.Head(env) + V(5, 0, 8), Do = function()
				env.Face("laugh")
			end },
			{ "eclipse", 0, Sfx = "RiserShort", Opts = { Land = 1.25 }, Do = function()
				Kit.OpenView(env, 104) -- nothing stands before the sun
			end },
			{ "eclipse", 0.2, Gaze = SUN, Act = { "shade", 0.4 }, Sfx = "WhooshLow", Do = function()
				env.Face("awe")
			end },
			{ "eclipse", 0.45, Light = { TOTAL, 0.75 } },
			{ "eclipse", 0.6, Shake = { 0.6, 0.8 } },
			{ "eclipse", 1, Sky = "Crimson" }, -- a quarter of a second ahead: it must be there under the flash
			{ "eclipse", 1.25, Sfx = "HitBraam", Shake = { 3, 1.2 }, Act = { "flinch", 0.15 }, Do = function()
				env.Wings("cover")
				env.Tremble(0.6)
			end },
			{ "eclipse", 1.25, Loose = true, Sfx = "HitBoom", Flash = { BLOOD, 0.5 }, Do = function()
				env.Punch(0.1)
			end },
			{ "eclipse", 1.3, Sfx = "BedStorm", Opts = { Volume = 0.6 } },
			{ "eclipse", 1.35, Sfx = "CueMythic" },
			{ "corona", 0, Sfx = "FireWings", Shake = { 1.2, 1.4 } },
			{ "corona", 0.15, Sfx = "HitCrater", Opts = { Volume = 0.8 }, Loose = true, Do = function()
				S.Wave(FIRE, 1, 130)
				S.Pebbles(3)
			end },
			{ "corona", 0.4, Sfx = "RockDebris", Light = { NIGHT, 1.2 } },
			{ "corona", 0.5, Act = { "lookBackGust", 0.3 }, Sfx = "EmbersLoop" },
			{ "corona", 1.2, Do = function()
				env.Wings("fold") -- out of the way of the face
			end },
			{ "face", 0, Act = { "hush", 0.2 }, Gaze = look, Do = function()
				env.Face("wince")
				env.Tremble(0.8)
			end, Sfx = "Heartbeat", Opts = { Volume = 0.9, Pitch = 0.7 } },
			{ "face", 0.45, Act = { "awe", 0.3 }, Do = function()
				env.Face("awe")
				env.Tremble(0.2)
			end, Sfx = "Heartbeat", Opts = { Volume = 0.9, Pitch = 0.75 } },
			{ "descend", 0, Do = function()
				if r.twin then
					env.PetShow(true, r.twin)
				end
				env.Wings("fold")
				env.PetBlack(true, GOLD, r.twin) -- a thread of light round it, or it would be black on black
			end, Act = { "awe", 0.3 }, Gaze = look, Sfx = "SpiritCall" },
			{ "descend", 0.1, Sfx = "ChoirSwell" },
			{ "descend", 0.6, Sfx = "RiserLong", Opts = { Land = 2.1, Volume = 0.8 } },
			{ "wings", 0, Do = function()
				if r.twin then
					env.PetShow(true, r.twin)
				end
			end },
			{ "wings", 0.7, Sfx = "FireWings", Light = { EMBER, 0.5 }, Shake = { 2.6, 1.1 }, Act = { "shade", 0.2 }, Do = function()
				env.Wings("open")
			end },
			{ "wings", 0.7, Sfx = "WingUnfurl", Loose = true, Flash = { FIRE, 0.4 }, Do = function()
				env.Punch(0.1)
			end },
			{ "wings", 0.72, Sfx = "HitBraam", Opts = { Volume = 0.8 } },
			{ "wings", 1.75, Sfx = "WhooshBig", Opts = { Land = 0.3 } },
			{ "wings", 2.05, Sfx = "WingSlam", Shake = { 3.4, 1 }, Act = { "gustHit", 0.12 } },
			{ "wings", 2.05, Sfx = "HitBoom", Loose = true, Do = function()
				set:Fire("Beat", CFrame.new(0, 26, -190), nil, 1)
				S.Pebbles(4)
				S.Wave(FIRE, 1, 260)
			end },
			{ "tiny", 0, Act = { "brace2", 0.3 }, Sfx = "MonsterBreath", Opts = { Volume = 0.7 } },
			{ "tiny", 1.2, Sfx = "RiserReverse", Land = { "fall", 0.72 } },
			{ "fall", 0, Do = function()
				if r.twin then
					env.PetShow(false, r.twin)
				end
				env.PetShow(true)
				env.PetAir(true)
				env.PetBlack(true, GOLD) -- it dives as the black thing it was: red light would paint a blue pet green
				env.PetPose("lean", 1)
				env.Wings("cover")
			end, Act = { "shade", 0.15 }, Gaze = function()
				return (r.petAt or P) + V(0, 1, 0)
			end, Sfx = "WhooshBy" },
			{ "fall", 0.72, Do = function()
				env.PetAir(false)
				env.PetBlack(false)
			end, Act = { "flinch", 0.1 }, Sfx = "HitCrater", Shake = { 3, 0.8 } },
			{ "fall", 0.72, Loose = true, Sfx = "HitBoom", Flash = { RGB(255, 226, 196), 0.2 }, Do = function()
				set:Fire("Land", P + V(0, 0.4, 0), nil, 1.2)
				env.Stage.Shockwave(env.At(P + V(0, 0.3, 0)), FIRE, 36, 0.7)
				S.Wave(FIRE, 1, 240)
				S.Pebbles(3)
				env.Punch(0.12)
			end },
			{ "fall", 1.0, Act = { "awe", 0.3 }, Do = function()
				env.Wings("fold")
				env.PetPose("perk", 2)
			end },
			{ "hero", 0.4, Sfx = "PetJoy", Act = { "laugh", 0.4 }, Do = function()
				env.Face("laugh")
			end },
			{ "two", 0, Act = { "proud", 0.4 }, Do = function()
				env.PetLook(Kit.Head(env))
			end },
			{ "two", 1.05, Do = function()
				env.PetTrick()
			end, Act = { "yes", 0.22 }, Sfx = "PetJoy" },
			{ "two", 1.9, Act = { "coo", 0.5 } },
		},
	})
end

function World.Step(env: any, film: any, dt: number)
	local r, S = env.Rare, env.Set
	local set = r.set
	local w, shot = PLAN:Now(film, env.Short, dt)
	local P, A = env.Marks.Pet, env.Marks.Avatar
	set:Clock(film.Speed)
	if w < 0.35 then
		env.Cloud.Show(env.Color:Lerp(WHITE, Kit.smooth(w, 0, 0.3)), 0.5)
	end
	S.Open(Kit.smooth(w, 0.3, 1.5), WHITE)
	local dark = Kit.smooth(w, AT.eclipse + 0.5, DARK + 0.1)
	S.Paint("Far", if dark > 0 then WHITE:Lerp(RGB(150, 40, 40), dark) else WHITE, 0.9)
	S.Paint("Ground", if dark > 0 then RGB(210, 206, 196):Lerp(RGB(96, 60, 62), dark) else RGB(210, 206, 196), 0.85 * Kit.smooth(w, 0.3, 1.2))
	S.Paint("Water", if dark > 0 then RGB(132, 200, 244):Lerp(RGB(150, 24, 26), dark) else RGB(132, 200, 244), Kit.smooth(w, 0.3, 1.2))
	S.Paint("Columns", if dark > 0 then WHITE:Lerp(RGB(190, 120, 104), dark) else WHITE, 0.9 * Kit.smooth(w, 0.3, 1.2))

	-- the moon takes the sun: grey stone by day, black by the time it stands before the light
	local come = Kit.smooth(w, AT.eclipse + 0.25, DARK)
	-- a picture of light leans with the lens, so it stands well behind the moon or its upper half would lie over it
	Hero.Shine(set, r.sun, SUN + V(0, 0, -150), 540 * (1 - 0.45 * come), if w > 0.35 and w < DARK then 1 - Kit.smooth(w, 0.35, 0.9) else 1)
	local bead = Kit.smooth(w, DARK - 0.16, DARK) * (1 - Kit.smooth(w, DARK + 0.05, DARK + 0.4))
	Hero.Shine(set, r.gem, SUN + V(116, 100, 60), 110 + 420 * bead, 1 - bead)
	if w > AT.eclipse then
		set:Put(r.moon, CFrame.new(SUN + V(-760 * (1 - come), 210 * (1 - come), 0)))
		if r.moon.Part then
			r.moon.Part.Color = RGB(160, 170, 148):Lerp(RGB(40, 22, 30), Kit.smooth(w, DARK - 0.5, DARK - 0.02)) -- (white would glow)
		end
	else
		set:Hide(r.moon)
	end
	local burn = Kit.back(w, AT.corona - 0.06, AT.corona + 0.4, 2.4)
	local thin = 0.72 * Kit.out(w, DARK - 0.02, DARK + 0.25) -- a bare ring of light the moment the disc is whole
	local k = if w < AT.corona - 0.06 then thin else math.max(thin, 0.72 + 0.28 * burn)
	Hero.Shine(set, r.haze, SUN + V(0, 0, -240), 860 * k, 1 - 0.55 * k)
	if w > DARK - 0.02 then
		local flick = 1 + 0.018 * math.sin(w * 9) + 0.012 * math.sin(w * 23)
		set:Size(r.inner, V(k * flick, k * flick, 1))
		set:Put(r.inner, CFrame.new(SUN + V(0, 0, -44)) * CFrame.Angles(0, 0, w * 0.13))
		if w > AT.corona - 0.06 then
			set:Size(r.outer, V(k * (2 - flick), k * (2 - flick), 1))
			set:Put(r.outer, CFrame.new(SUN + V(0, 0, -76)) * CFrame.Angles(0, 0, -w * 0.08))
		end
	end

	-- the plain cracks open in fire, thorns stand up out of it
	local crack = Kit.out(w, AT.corona + 0.08, AT.corona + 0.7, 2)
	if crack > 0 then
		for _, c in r.cracks do
			set:Size(c, V(math.max(0.05, crack), 1, math.max(0.05, crack)))
			set:Put(c, CFrame.new(0, 0.38, 0)) -- over the puddles, the highest of which lies at 0.32
			if c.Part then
				c.Part.Color = FIRE:Lerp(GOLD, 0.25 + 0.2 * math.sin(w * 5))
			end
		end
	end
	for _, q in r.thorns do
		local up = Kit.back(w, q.at, q.at + 0.34, 1.6)
		if w > q.at then
			set:Put(q.p, q.cf * CFrame.new(0, -q.high * (1 - up), 0))
		else
			set:Hide(q.p)
		end
	end

	-- the black thing before the disc
	local down = Kit.smooth(w, AT.descend - 0.2, AT.descend + 1.9)
	local hang = V(0, SHADE.Y + 128 * (1 - down) + 2.4 * math.sin(w * 1.7), SHADE.Z - 210 * (1 - down))
	local beat = Kit.smooth(w, BEAT - 0.42, BEAT - 0.12) -- raised for the blow
	local blow = Kit.into(w, BEAT - 0.12, BEAT + 0.06, 2) * (1 - Kit.smooth(w, BEAT + 0.3, BEAT + 1.3))
	hang += V(0, 12 * blow, 0)
	r.shadeAt = hang + V(0, 26, 0)
	if r.twin and w < AT.fall then
		env.PetAt(CFrame.lookAt(hang, hang + V(0, 0, 1)), r.twin)
	end

	-- its wings of fire: they fan out plume after plume; after it has gone they burn on in the sky and beat slowly
	local fade = Kit.smooth(w, AT.fall + 0.1, AT.hero)
	for _, q in r.plumes do
		local from = AT.wings + 0.5 + 0.045 * q.i
		if w < from then
			set:Hide(q.p)
			continue
		end
		local out = Kit.back(w, from, from + 0.5, 1.5)
		-- the whole arm swings about the shoulder, the plumes follow it a little late
		local lift = 0.06 * math.sin(w * 1.9 - 0.7 * q.t) + 0.24 * beat * (1 - blow) - 1.02 * blow
		local a = Kit.lerp(-1.45, q.open, out) + lift * (1 + 0.2 * q.t)
		local root = hang + armAt(q.side, q.t, lift, 0.3 + 0.7 * Kit.out(w, AT.wings + 0.5, AT.wings + 1.05, 2)) - V(0, 0, 0.5 * q.i)
		local size = math.max(0.05, 0.3 + 0.7 * out) * (1 - 0.14 * fade)
		set:Size(q.p, V(1 + 0.05 * math.sin(w * 13 + q.i), size * (1 + 0.03 * math.sin(w * 17 + q.i * 2)), 1))
		set:Put(q.p, CFrame.new(root) * CFrame.Angles(0, q.side * -0.16, -q.side * (math.pi / 2 - a)))
	end
	for i, f in r.fires do
		local side = if i == 1 then -1 else 1
		set:Put(f, CFrame.new(hang + V(side * 78, 62, -14)) * CFrame.Angles(0, 0, side * 0.4))
		set:Rate(f, if w > SPREAD - 0.2 then (if w < AT.fall then 26 else 14) else 0)
	end

	-- down out of the embers, to the player's side
	if w >= AT.fall then
		local u = Kit.seg(w, AT.fall + 0.05, LAND)
		local from = V(16, 54, -84)
		local at = from:Lerp(P, u) + V(0, 20 * u * (1 - u), 0)
		if u < 1 then
			Hero.Place(env, at, (P - from + V(0, 14 * (1 - 2 * u), 0)).Unit:Lerp(V(0, 0, 1), Kit.smooth(u, 0.7, 1)))
		else
			Hero.Place(env, P + V(0, Hero.Bounce(w, LAND, 0.5), 0))
		end
		set:Put(r.trail, CFrame.new(at + V(0, env.PetSize.Y * 0.5, 0)))
	end
	set:Rate(r.trail, if w > AT.fall and w < LAND then 80 else 0)
	-- the wingbeat shoves the player back; it is at its place again for the pet
	local push = 2.6 * Kit.out(w, BEAT, BEAT + 0.5) * (1 - Kit.smooth(w, AT.fall - 0.02, AT.fall))
	-- in the last picture it stands a step behind the pet
	env.AvatarAt(if shot == "two" then CFrame.lookAt(A + V(0, 0, -2), V(0, 0, -0.5)) else CFrame.lookAt(A, if w < AT.fall then V(0, 0, -30) else V(0, 0, 0)) * CFrame.new(0, 0, push))

	r.lamp.Light.Brightness = if shot == "face" then 2.4 + 0.5 * math.sin(w * 17) elseif w > AT.corona then 1 else 0
	set:Put(r.lamp, CFrame.new(Kit.Head(env, 0.9) + (if shot == "face" then V(-3, 1, -5) else V(3, 1, -6))))
	r.key.Light.Brightness = 1.5 * Kit.smooth(w, LAND, LAND + 0.4)
	set:Put(r.key, CFrame.new(P + V(3, env.PetSize.Y + 1.5, env.PetSize.Z * 0.5 + 5)))
	set:Put(r.embers, CFrame.new(-4, 6, -14))
	set:Rate(r.embers, if w > AT.corona + 0.2 then 34 else 0)
	set:Flush()
end

function World.Clean(env: any)
	Kit.Clean(env)
	env.Rare = nil
end

return World
