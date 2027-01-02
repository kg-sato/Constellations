--!strict
-- Mythic: the eclipse. The cloud comes apart softly and it is a bright day: that was all? Then a black moon slides over the
-- sun, and in one second the day goes black and red. A corona burns round it, the plain cracks open in fire, thorns of rock
-- stand up. From here on we see with his eyes (LookUp): out of the black sun something black comes down over us and opens two wings of fire,
-- two hundred studs from tip to tip; one beat of them drives a storm of embers at us, and out of it comes the pet, as tall as a tower.
local Kit = require(script.Parent:WaitForChild("RareWorldKit")) :: any
local Hero = require(script.Parent:WaitForChild("HeroShots")) :: any
local FXKit = Kit.FX
local Shine = Kit.Shine
local T = FXKit.T
local V = Vector3.new
local RGB = Color3.fromRGB

local PLAN = Kit.Plan({
	{ "calm", 2.0, 0.9 },
	{ "eclipse", 2.2, 1.5 },
	{ "corona", 1.7 },
	{ "shade", 1.9 },
	{ "wings", 2.7, 1.9 },
	{ "come", 1.6, 1.2 },
	{ "bend", 1.5, 1.0 },
	{ "roar", 1.5 },
	{ "hero", 2.0, 1.5 },
	{ "two", 3.5, 3 },
})
local AT = PLAN.At
local DARK = AT.eclipse + 1.25 -- the disc is whole
local SPREAD = AT.wings + 1.05 -- the wings are open
local BEAT = AT.wings + 2.05 -- the one beat
local SUN = V(0, 322, -660)
local SHADE = V(0, 9, -236) -- where its wings of fire burn on once it has come to us: under the black sun, before the glow of the horizon
local WHITE, FIRE, GOLD, BLOOD = Color3.new(1, 1, 1), RGB(255, 96, 34), RGB(255, 196, 92), RGB(226, 24, 34)
local DAY = { ClockTime = 11.5, Brightness = 2, Ambient = RGB(94, 102, 118), OutdoorAmbient = RGB(122, 132, 152), AtmosphereDensity = 0.14, AtmosphereColor = RGB(200, 224, 255), AtmosphereDecay = RGB(130, 160, 210), Haze = 0.5 }
-- while the moon comes over there is no haze: the day's blue one lay on it and on the hills until the new sky was in
local TOTAL = { ClockTime = 12, Brightness = 0.6, Ambient = RGB(70, 22, 24), OutdoorAmbient = RGB(118, 36, 34), AtmosphereDensity = 0, Haze = 0, Glare = 0 }
local NIGHT = { ClockTime = 12, Brightness = 0.6, Ambient = RGB(70, 22, 24), OutdoorAmbient = RGB(118, 36, 34), AtmosphereDensity = 0.24, AtmosphereColor = RGB(150, 36, 30), AtmosphereDecay = RGB(90, 14, 18), Haze = 1.2, Glare = 0 }
local EMBER = { Brightness = 1.35, Ambient = RGB(118, 70, 66), OutdoorAmbient = RGB(168, 98, 86) }

-- his moves in this world: he expects a bang, gets sunshine and sits down in it with one foot wagging, scrambles up as it goes out, and hops on the
-- hot cracks (the signs of the angles: Flight/BodyPose)
local BodyPose = require(script.Parent.Parent.Parent:WaitForChild("Flight"):WaitForChild("BodyPose")) :: any
local function K(x: number, y: number?, z: number?): Vector3
	return V(x, y or 0, z or 0) * math.rad(1)
end
BodyPose.POSES.sunWince = { RootDrop = V(-0.09), Waist = K(4, -26, -12), Neck = K(-18, -30, -10), LArm = K(70, 0, 24), RArm = K(20, 0, 30), LElbow = K(74), RElbow = K(60), LLeg = K(58, 0, 14), RLeg = K(14, 0, 10), LKnee = K(-80), RKnee = K(-40) }
BodyPose.POSES.sunSeat = { Root = K(30), RootDrop = V(0.98), Waist = K(4), Neck = K(4), LArm = K(-62, 0, -18), RArm = K(-62, 0, 18), LElbow = K(4), RElbow = K(4), LLeg = K(88, 0, 4), RLeg = K(92, 0, -8), LKnee = K(-48), RKnee = K(-22) }
BodyPose.POSES.sunStand = { Root = K(-14), RootDrop = V(0.37), Waist = K(-10), Neck = K(34), LArm = K(-10, 0, -40), RArm = K(44, 0, 10), LElbow = K(30), RElbow = K(16), LLeg = K(92, 0, -10), RLeg = K(-6, 0, 10), LKnee = K(-100), RKnee = K(-70) }
BodyPose.POSES.sunShrink = { RootDrop = V(0.62), Waist = K(-30), Neck = K(34), LArm = K(72, 0, 16), RArm = K(72, 0, -16), LElbow = K(48), RElbow = K(48), LLeg = K(112, 0, -8), RLeg = K(112, 0, 8), LKnee = K(-138), RKnee = K(-138) }
BodyPose.POSES.fireHopL = { Waist = K(-8, 0, 12), Neck = K(-22), LArm = K(20, 0, -112), RArm = K(20, 0, 64), LElbow = K(30), RElbow = K(30), LLeg = K(92, 0, -12), RLeg = K(6, 0, 4), LKnee = K(-104), RKnee = K(-14) }
BodyPose.POSES.fireHopR = { Waist = K(-8, 0, -12), Neck = K(-22), LArm = K(20, 0, -64), RArm = K(20, 0, 112), LElbow = K(30), RElbow = K(30), LLeg = K(6, 0, -4), RLeg = K(92, 0, 12), LKnee = K(-14), RKnee = K(-104) }
BodyPose.POSES.fireSlack = { RootDrop = V(-0.09), Waist = K(24), Neck = K(26), LArm = K(-26, 0, -14), RArm = K(-26, 0, 14), LElbow = K(4), RElbow = K(4), LLeg = K(20, 0, -10), RLeg = K(16, 0, 10), LKnee = K(-46), RKnee = K(-42) }
BodyPose.REACTIONS.sunBask = { Loop = 3, { "sunSeat", 0.26, "in", Move = V(0, 0, 0.8) }, { "sunSeat", 0.18, Hop = 0.3, Move = V(0, 0, 0.8) }, { "sunSeat", 0.22, Move = V(0, 0, 0.8), Add = { RLeg = K(0, 0, 16), Neck = K(0, 0, 5) } }, { "sunSeat", 0.22, Move = V(0, 0, 0.8), Add = { Neck = K(0, 0, -5) } } }
BodyPose.REACTIONS.sunGone = { { "sunSeat", 0.12, "out", Move = V(0, 0, 0.8), Add = { Root = K(-24), Neck = K(26) } }, { "sunStand", 0.3, "out", Hold = 0.1, Move = V(0, 0, 0.4) }, { "fireSlack", 0.4 } }
BodyPose.REACTIONS.sunSmall = { { "sunShrink", 0.5, "out" } }
BodyPose.REACTIONS.fireHop = { Loop = 1, { "fireHopL", 0.14, Hop = 0.34 }, { "fireHopR", 0.14, Hop = 0.34 } }

local World = { Length = PLAN.Length, Short = PLAN.Short, Settle = AT.two, SettleShort = PLAN.AtShort.two }

-- one wing: an arm of fire from the shoulder (0) over the elbow to the wrist (1), and the plumes on it, from the tip inward:
-- piece, scale, where on the arm it grows, how far it points up when the wing is open (degrees). The first two are the arm
local PLUMES = {
	{ "PlumeShort", 0.62, 0, 40 }, { "PlumeShort", 0.6, 0.5, 26 },
	{ "PlumeLong", 0.84, 1, 60 }, { "PlumeLong", 0.92, 1, 43 }, { "PlumeLong", 0.92, 0.97, 27 }, { "PlumeLong", 0.88, 0.92, 12 }, { "PlumeLong", 0.8, 0.84, -3 },
	{ "PlumeMid", 0.98, 0.72, -18 }, { "PlumeMid", 0.88, 0.58, -32 }, { "PlumeMid", 0.76, 0.43, -45 }, { "PlumeShort", 1.06, 0.28, -57 }, { "PlumeShort", 0.9, 0.13, -68 },
}
local THORNS = { { -54, -36, 0.42, 0.3 }, { 56, -36, 0.46, 2.4 }, { -74, -16, 0.62, 0.9 }, { 80, -26, 0.76, 2.9 }, { -112, -74, 1, 0.2 }, { 124, -88, 1.15, 3.4 }, { -132, -124, 1.3, 1.2 }, { 134, -136, 1.4, 2 } }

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
				local q: any = { p = set:Piece(c[1], { Scale = c[2] :: number, Color = RGB(176, 70, 20) }), side = side, i = i, t = c[3] :: number, open = math.rad(c[4] :: number) }
				if q.p.Part then -- the plume is only the quill: fire runs up it, white at the root, red and ragged past its tip
					q.root, q.tip = Instance.new("Attachment"), Instance.new("Attachment")
					q.root.Parent, q.tip.Parent = q.p.Part, q.p.Part
					local b = Instance.new("Beam")
					b.Texture, b.TextureMode, b.TextureSpeed = FXKit.tex("vfx_fire_strip") or T.beamSoft, Enum.TextureMode.Stretch, if env.Calm then 0.2 else 0.9 + 0.1 * (i % 4)
					b.LightEmission, b.LightInfluence, b.FaceCamera, b.Segments, b.Brightness = 0.6, 0, true, 6, 1.6
					b.Width0, b.Width1 = 1.7 * q.p.Part.Size.X, 0.6 * q.p.Part.Size.X
					b.Color, b.Transparency = FXKit.cs(WHITE, RGB(255, 226, 150), GOLD, FIRE), FXKit.seqT({ 0, 0.1, 0.7, 0.05, 1, 1 })
					b.Attachment0, b.Attachment1, b.Parent = q.root, q.tip, q.p.Part
				end
				table.insert(r.plumes, q)
			end
		end
	end
	for i, c in THORNS do
		if not (env.Phone and i > 2 and i < 5) then
			table.insert(r.thorns, { p = set:Piece("Thorn", { Scale = c[3] }), cf = CFrame.new(c[1], -3, c[2]) * CFrame.Angles(0, c[4], 0), high = 92 * c[3], at = AT.corona + 0.15 + 0.004 * V(c[1], 0, c[2]).Magnitude })
		end
	end
	-- (looked up at every film: a test puts a newer one in)
	r.up = (require((script.Parent :: Instance):FindFirstChild("LookUp") :: ModuleScript) :: any).New(env, set, PLAN, {
		Shots = { shade = "shade", loom = "wings", come = "come", bend = "bend", roar = "roar", hero = "hero" }, Above = true, Deep = RGB(92, 10, 14), Rim = GOLD, Under = GOLD, Key = RGB(226, 232, 255), Bright = 1.7, Dust = FXKit.cs(RGB(150, 84, 66), RGB(80, 44, 44)), Wind = FXKit.cs(GOLD, FIRE) })
	-- the first look at it: it comes down before a blaze of its own, so that its shape stands out from the black disc
	r.blaze = { Hero.Glow(set, T.glow, FIRE, 2.4), Hero.Glow(set, T.glow, GOLD, 2.6) }
	r.rim = set:Stream("Rim", V(40, 34, 3), { tex = T.flame, book = "loop", life = NumberRange.new(0.5, 0.9), size = FXKit.seq({ 9, 15, 0 }), alpha = FXKit.fade(0.05, 0.12, 0.5), speed = NumberRange.new(10, 26), accel = V(0, 26, 0), spread = Vector2.new(20, 20), rot = NumberRange.new(-16, 16), color = FXKit.cs(WHITE, GOLD, FIRE), brightness = 1.8, shape = Enum.ParticleEmitterShape.Box })
	-- the light that gets round the black moon: it comes from behind it, so none of it lies over its face
	r.beams = {}
	for i = 1, if env.Phone then 6 else 9 do
		local a = 2 * math.pi * (i + 0.3 * math.sin(i * 2.7)) / (if env.Phone then 6 else 9)
		local way, back = V(math.cos(a), math.sin(a), 0), SUN + V(0, 0, -130)
		r.beams[i] = { s = Shine.Shaft(set.Folder, env.At(back + way * 130), env.At(back + way * (430 + 130 * (i % 3))), { Color = if i % 2 == 0 then FIRE else GOLD, Width = 42 + 16 * (i % 2), Spread = 2.6, Alpha = 0.6 }), i = i, k = -1 }
		r.beams[i].s.Show(0)
	end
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
	r.fires = {}
	for i = 1, 2 do -- the flame that runs along each wing
		r.fires[i] = set:Stream("WingFire", V(120, 30, 6), { tex = T.flame, book = "loop", life = NumberRange.new(0.6, 1.1), size = FXKit.seq({ 12, 20, 0 }), alpha = FXKit.fade(0.1, 0.12, 0.5), speed = NumberRange.new(8, 26), accel = V(0, 18, 0), spread = Vector2.new(24, 24), rot = NumberRange.new(-18, 18), color = FXKit.cs(WHITE, GOLD, FIRE), brightness = 1.7, shape = Enum.ParticleEmitterShape.Box })
	end
	r.embers = set:Stream("Embers", V(90, 12, 80), { tex = T.ember, life = NumberRange.new(2, 4), size = FXKit.seq({ 0.5, 0.36, 0 }), alpha = FXKit.fade(0, 0.1, 0.5), speed = NumberRange.new(1, 4), accel = V(2.4, 3.4, 1), color = FXKit.cs(GOLD, FIRE), brightness = 2.4, shape = Enum.ParticleEmitterShape.Box })
	env.Set.Preload({ "Morning", "Crimson" })
end

function World.Film(env: any, short: boolean)
	local set, r, S = env.Rare.set, env.Rare, env.Set
	local t0, tl = Kit.Two(env, 14, 0, 26, 1.24)
	local t1 = Kit.Two(env, 5, 1.5, 26, 1.16)
	local film = {

		Cards = "hero",
		Shots = {
			calm = { Grade = { Contrast = 0.06, Saturation = 0.04, In = 0.9 }, Mm = { 40, 30 }, Hand = 0.15, Ease = "InOut", Cam = { V(5.5, 2.2, 14), V(4.5, 3, 20) }, Look = { V(-3.2, 2.8, 0), V(-3.4, 4.6, -10) } },
			eclipse = { Mm = { 24, 21 }, Hand = 0.3, Cam = { V(-14, 1.6, 18), V(-13, 1.9, 22), V(-12, 2.4, 29) }, Look = { V(-2, 74, -200), V(0, 86, -200) } },
			corona = { Mm = 23, Hand = 0.25, Cam = { V(15, 1.8, 28), V(6, 2.5, 30) }, Look = { V(-19, 31, -80), V(-13, 40, -90) } },
			two = { Mm = 26, Hand = 0.08, Ease = "Out", Cam = { t0, t1 }, Look = tl + V(0, 0.3, 0) },
		},
		Slow = { { "eclipse", 1.2, Speed = 0.3, For = 0.6, In = 0.08, Out = 0.08 }, { "wings", 0.72, Speed = 0.3, For = 0.8, In = 0.14, Out = 0.08 } },
		Cues = {
			{ "calm", 0, Act = { "sunWince", 0.1 }, Gaze = false, Do = function()
				env.Plain.Rain(0)
				-- the sun painted on it goes behind the camera: the one that dies is ours. (The engine shows a new sky, and its light, a
				-- quarter of a second late: as the cloud bursts)
				env.Sky("Morning", V(0, 180, 0))
			end },
			{ "calm", 0.25, Light = { DAY, 0.9 }, Sfx = "WhooshLow", Opts = { Volume = 0.6 } },
			{ "calm", 0.3, Do = function()
				env.Cloud.Hide()
			end },
			{ "calm", 0.6, Act = { "sunBask", 0.26 }, Gaze = V(6, 9, 6) },
			{ "calm", 0.3, Loose = true, Sfx = "RevealPop", Opts = { Volume = 0.5 }, Flash = { WHITE, 0.2 }, Do = function()
				env.Cloud.Pop(1)
			end },
			{ "calm", 0.35, Sfx = "BedSky" },
			{ "calm", 1.15, Gaze = Kit.Head(env) + V(5, 0, 8), Do = function()
				env.Face("laugh")
			end },
			{ "eclipse", 0, Sfx = "RiserShort", Opts = { Land = 1.25 }, Do = function()
				Kit.OpenView(env, 126) -- nothing stands before the sun
			end },
			{ "eclipse", 0.2, Gaze = SUN, Act = { "sunGone", 0.2 }, Sfx = "WhooshLow", Do = function()
				env.Face("awe")
			end },
			{ "eclipse", 0.45, Light = { TOTAL, 0.75 } },
			{ "eclipse", 0.6, Shake = { 0.6, 0.8 } },
			{ "eclipse", 1, Sky = "Crimson" }, -- a quarter of a second ahead: it must be there under the flash
			{ "eclipse", 1.25, Sfx = "HitBraam", Shake = { 3, 1.2 }, Act = { "sunSmall", 0.2 }, Do = function()
				env.Wings("fold")
				env.Tremble(0.6)
			end },
			{ "eclipse", 1.25, Loose = true, Sfx = "HitBoom", Flash = { BLOOD, 0.5 }, Do = function()
				env.Punch(0.1)
			end },
			{ "eclipse", 1.3, Sfx = "BedStorm", Opts = { Volume = 0.6 } },
			{ "eclipse", 1.05, Sfx = "MusicReveal", Opts = { Land = 0.3 } },
			{ "corona", 0, Sfx = "FireWings", Shake = { 1.2, 1.4 } },
			{ "corona", 0.15, Sfx = "HitCrater", Opts = { Volume = 0.8 }, Loose = true, Do = function()
				S.Wave(FIRE, 1, 130)
				S.Pebbles(3)
			end },
			{ "corona", 0.4, Sfx = "RockDebris", Light = { NIGHT, 1.2 } },
			{ "corona", 0.5, Act = { "fireHop", 0.2 }, Sfx = "EmbersLoop" },
			{ "corona", 1.2, Do = function()
				env.Wings("fold") -- out of the way of the face
			end },
			{ "shade", 0, Sfx = "SpiritCall" },
			{ "shade", 0.1, Sfx = "ChoirSwell" },
			{ "shade", 0.15, Sfx = "Heartbeat", Opts = { Volume = 0.9, Pitch = 0.7 } },
			{ "shade", 0.6, Sfx = "RiserLong", Opts = { Land = 2.0, Volume = 0.8 } },
			{ "wings", 0.7, Sfx = "FireWings", Light = { EMBER, 0.5 }, Shake = { 2.6, 1.1 } },
			{ "wings", 0.7, Sfx = "WingUnfurl", Loose = true, Flash = { FIRE, 0.4 }, Do = function()
				env.Punch(0.1)
			end },
			{ "wings", 0.72, Sfx = "HitBraam", Opts = { Volume = 0.8 } },
			{ "wings", 1.75, Sfx = "WhooshBig", Opts = { Land = 0.3 } },
			{ "wings", 2.05, Sfx = "WingSlam", Shake = { 3.4, 1 } },
			{ "wings", 2.05, Sfx = "HitBoom", Loose = true, Do = function()
				set:Fire("Beat", CFrame.new(0, 26, -150), nil, 1)
				S.Pebbles(4)
				S.Wave(FIRE, 1, 260)
			end },
			{ "come", 0, Loose = true, Flash = { RGB(255, 226, 196), 0.2 }, Do = function()
				S.Wave(FIRE, 1, 240)
				S.Pebbles(3)
			end },
			{ "roar", 0.54, Loose = true, Flash = { FIRE, 0.3 } },
			{ "hero", 0.4, Sfx = "PetJoy" },
			{ "two", 1.05, Sfx = "PetJoy" },
		},
	}
	r.up.Dress(film)
	return PLAN:Film(env, short, film)
end

function World.Step(env: any, film: any, dt: number)
	local r, S = env.Rare, env.Set
	local set = r.set
	local w, shot = PLAN:Now(film, env.Short, dt)
	local P, A = env.Marks.Pet, env.Marks.Avatar
	env.AvatarAt(CFrame.lookAt(A, if w < AT.eclipse then A + V(1, 0, 0.4) else V(0, 0, -30)))
	r.up.Step(w, shot, dt)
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
	S.Shafts(1 - Kit.smooth(w, AT.eclipse, AT.eclipse + 0.4)) -- the day's beams would lie across the moon
	for _, b in r.beams do
		local k = if w < AT.corona then 0 else Kit.smooth(w, AT.corona, AT.corona + 0.5) * (0.7 + 0.3 * math.sin((if env.Calm then 0 else w) * 1.3 + b.i * 2.1))
		if math.abs(k - b.k) > 0.03 then
			b.k = k
			b.s.Show(k)
		end
	end
	if w > AT.eclipse then
		set:Put(r.moon, CFrame.new(SUN + V(-760 * (1 - come), 210 * (1 - come), 0)))
		if r.moon.Part then
			r.moon.Part.Color = RGB(160, 170, 148):Lerp(RGB(86, 38, 44), Kit.smooth(w, DARK - 0.5, DARK - 0.02)) -- (white would glow; its craters stay to be seen in the dark: a black disc was a hole)
		end
	else
		set:Hide(r.moon)
	end
	local burn = Kit.back(w, AT.corona - 0.06, AT.corona + 0.4, 2.4)
	local thin = 0.72 * Kit.out(w, DARK - 0.02, DARK + 0.25) -- a bare ring of light the moment the disc is whole
	local k = if w < AT.corona - 0.06 then thin else math.max(thin, 0.72 + 0.28 * burn)
	Hero.Shine(set, r.haze, SUN + V(0, 0, -240), 860 * k, 1 - 0.55 * k)
	if w > DARK - 0.02 then
		local lick = 1 + 0.018 * math.sin(w * 9) + 0.012 * math.sin(w * 23)
		set:Size(r.inner, V(k * lick, k * lick, 1))
		set:Put(r.inner, CFrame.new(SUN + V(0, 0, -44)) * CFrame.Angles(0, 0, w * 0.13))
		if w > AT.corona - 0.06 then
			set:Size(r.outer, V(k * (2 - lick), k * (2 - lick), 1))
			set:Put(r.outer, CFrame.new(SUN + V(0, 0, -76)) * CFrame.Angles(0, 0, -w * 0.08))
		end
	end

	-- the plain cracks open in fire, thorns stand up out of it
	local crack = Kit.out(w, AT.corona + 0.08, AT.corona + 0.7, 2)
	if crack > 0 then
		for i, c in r.cracks do
			set:Size(c, V(math.max(0.05, crack), 1, math.max(0.05, crack)))
			set:Put(c, CFrame.new(0, (if i == 1 then 0.34 else 0.605) - (if env.Low then 0.26 else 0), 0)) -- over the puddles, and in no plane with the steps of the ground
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

	-- the black thing before the disc: its wings are where it is, until it has come to us
	local beat = Kit.smooth(w, BEAT - 0.42, BEAT - 0.12) -- raised for the blow
	local blow = Kit.into(w, BEAT - 0.12, BEAT + 0.06, 2) * (1 - Kit.smooth(w, BEAT + 0.3, BEAT + 1.3))
	local hang = if w >= AT.shade and w < AT.come then r.up.At + V(0, 0, -26) else V(0, SHADE.Y + 2.4 * math.sin(w * 1.7), SHADE.Z)
	hang += V(0, 12 * blow, 0)
	local blaze = if w < AT.shade then 0 else 1 - Kit.smooth(w, AT.wings + 0.4, AT.wings + 1)
	local flick = 1 + 0.05 * math.sin(w * 11) + 0.03 * math.sin(w * 23)
	Hero.Shine(set, r.blaze[1], hang + V(0, 24, -16), 150 * flick, 1 - 0.8 * blaze)
	Hero.Shine(set, r.blaze[2], hang + V(0, 22, -12), 84 * (2 - flick), 1 - 0.9 * blaze)
	set:Put(r.rim, CFrame.new(hang + V(0, 14, -8)))
	set:Rate(r.rim, if blaze > 0.3 then 46 else 0)

	-- its wings of fire: they fan out plume after plume; after it has gone they burn on in the sky and beat slowly
	local fade = if w < AT.come then 0 else 1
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
		local root = hang + armAt(q.side, q.t, lift, 0.3 + 0.7 * Kit.out(w, AT.wings + 0.5, AT.wings + 1.05, 2)) - V(0, 0, 1.6 * q.i) -- (half a stud each was just what the turned plumes lost by it: every second one lay in the plane of the last)
		local size = math.max(0.05, 0.3 + 0.7 * out) * (1 - 0.14 * fade)
		set:Size(q.p, V(0.34 + 0.04 * math.sin(w * 13 + q.i), size * (1 + 0.03 * math.sin(w * 17 + q.i * 2)), 1))
		if q.root then
			local long = q.p.Part.Size.Y
			q.root.Position, q.tip.Position = V(0, -0.46 * long, 0), V(0, 0.72 * long, 0)
		end
		set:Put(q.p, CFrame.new(root) * CFrame.Angles(0, q.side * -0.16, -q.side * (math.pi / 2 - a)))
	end
	for i, f in r.fires do
		local side = if i == 1 then -1 else 1
		set:Put(f, CFrame.new(hang + V(side * 78, 62, -14)) * CFrame.Angles(0, 0, side * 0.4))
		set:Rate(f, if w > SPREAD - 0.2 then (if w < AT.come then 26 else 14) else 0)
	end

	r.lamp.Light.Brightness = if w > AT.corona and not r.up.On then 1 else 0
	set:Put(r.lamp, CFrame.new(Kit.Head(env, 0.9) + V(3, 1, -6)))
	r.key.Light.Brightness = if shot == "two" then 1.5 else 0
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
