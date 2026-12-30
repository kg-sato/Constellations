--!strict
-- Common: the breeze. He draws both wings back and with one great beat of them blows the storm cloud open; the gust runs out over the
-- plain and takes the whole storm with it. The pet tumbles out of the cloud's last puffs, about three seconds after the film began
-- (owner, 2026-12-27: "Reduce the length of the cutscene, way too long should be around 3 sec to reach the reveal"). Behind it
-- stands the sky of the section the player has flown in, and the rock turns to meadow. In the short film it comes out in a way of its own (Exits).
local Kit = require(script.Parent:WaitForChild("RareWorldKit")) :: any
local Hero = require(script.Parent:WaitForChild("HeroShots")) :: any
local Exits = require(script.Parent:WaitForChild("Exits")) :: any
local Takes = require(script.Parent:WaitForChild("Takes")) :: any
local FXKit = Kit.FX
local T = FXKit.T
local V = Vector3.new
local RGB = Color3.fromRGB

local PLAN = Kit.Plan({
	{ "gust", 1.1, 0.95 },
	{ "pop", 1, 0.95 },
	{ "hero", 1.5, 1.35 },
	{ "two", 1.9, 1.7 },
})
local AT = PLAN.At
local BLOW = AT.gust + 0.3
local LAND = AT.pop + 0.6
local WHITE, SUN, GREEN = Color3.new(1, 1, 1), RGB(255, 244, 200), RGB(104, 178, 80)
local MORNING = { ClockTime = 10, Brightness = 2, Ambient = RGB(124, 124, 130), OutdoorAmbient = RGB(152, 152, 162), AtmosphereDensity = 0.16, AtmosphereColor = RGB(190, 220, 255),
	AtmosphereDecay = RGB(120, 160, 220), Haze = 0.6 }

-- his moves in this world: low as a sprinter he draws his arms and wings back, throws them forward, is carried off his feet by his own
-- beat and lands with his arms still out (the signs of the angles: Flight/BodyPose)
local BodyPose = require(script.Parent.Parent.Parent:WaitForChild("Flight"):WaitForChild("BodyPose")) :: any
local function K(x: number, y: number?, z: number?): Vector3
	return V(x, y or 0, z or 0) * math.rad(1)
end
BodyPose.POSES.breezeCoil = { Root = K(-10), RootDrop = V(0.34), Waist = K(-30), Neck = K(36), LArm = K(-76, 0, -36), RArm = K(-76, 0, 36), LElbow = K(12), RElbow = K(12), LLeg = K(74, 0, -8), RLeg = K(14, 0, 8), LKnee = K(-88), RKnee = K(-62) }
BodyPose.POSES.breezeStroke = { Root = K(-14), RootDrop = V(-0.1), Waist = K(-16), Neck = K(26), LArm = K(94, 0, -20), RArm = K(94, 0, 20), LElbow = K(6), RElbow = K(6), LLeg = K(48, 0, -8), RLeg = K(-32, 0, 8), LKnee = K(-40), RKnee = K(-28) }
BodyPose.POSES.breezeLand = { RootDrop = V(0.18), Waist = K(4), Neck = K(8), LArm = K(48, 0, -52), RArm = K(48, 0, 52), LElbow = K(18), RElbow = K(18), LLeg = K(40, 0, -18), RLeg = K(32, 0, 18), LKnee = K(-60), RKnee = K(-54) }
BodyPose.REACTIONS.breezeWind = { { "breezeCoil", 0.5, "out" }, { "breezeCoil", 0.6, Add = { Waist = K(-8), LArm = K(-16), RArm = K(-16), Neck = K(6) } } }
BodyPose.REACTIONS.breezeBlow = { { "breezeStroke", 0.1, "out", Hop = 0.5 }, { "breezeStroke", 0.34, Hop = 1.2, Move = V(0, 0, 0.8), Add = { LArm = K(-30), RArm = K(-30), LLeg = K(16) } }, { "breezeLand", 0.14, "out", Move = V(0, 0, 1) },
	{ "breezeLand", 0.9, Move = V(0, 0, 1), Add = { Waist = K(-6), Neck = K(8), LArm = K(-16), RArm = K(-16) } } }

local World = { Length = PLAN.Length, Short = PLAN.Short, Settle = AT.two, SettleShort = PLAN.AtShort.two }

-- the way in (RevealRamp), one picture: the cloud raps once, he crouches and draws back
function World.Lead(K: any): number
	local x = K.env.Marks.Avatar.X
	local far = math.max(1, -x / 7) -- a wide pet keeps him farther off: the lens holds them both
	table.insert(K.shots, { At = 0, Mm = { 38, 42 }, Hand = 0.35, Cam = { V(0.5 * x + 6, 2.2, 14.5 * far), V(0.5 * x + 4.4, 1.7, 12.8 * far) }, Look = { V(0.5 * x - 0.4, 3, 0), V(0.5 * x - 0.8, 2.9, 0) },
		Grade = { Tint = RGB(226, 234, 255), Contrast = 0.12, Saturation = -0.08 } })
	K.sfx(0, "BedStorm", 0.8)
	K.act(0, "stand", 0.01)
	K.knock(0.4, 1, 0.25, true)
	K.act(0.45, "breezeWind", 0.1, "open")
	K.sfx(0.48, "FeatherFlutter", 0.8)
	K.sfx(0.5, "BreathIn", 0.5)
	return if K.short then 1.2 else 1.3
end

function World.Prepare(env: any)
	if not env.Short then
		env.Take.Exit = "own" -- the whole film has one clean course
	end
	local set = Kit.Set(env, "Common")
	local r: any = { set = set, puffs = {}, feathers = {}, far = {} }
	env.Rare = r
	for i = 1, if env.Phone then 7 else 12 do -- the storm cloud's own cloth, flung past the lens
		local a = i * 2.399
		r.puffs[i] = { p = set:Piece(if i % 2 == 0 then "PuffA" else "PuffB", { World = "Shared", Scale = 0.05 + 0.08 * Kit.rnd(i) }), far = 15 + 26 * Kit.rnd(i, 3), spin = 5 * Kit.rnd(i, 4) - 2.5,
			dir = (V(math.sin(a), 0.1 + 0.55 * Kit.rnd(i, 2), 0.45 + math.cos(a)) + V(0.9, 0, 0)).Unit } -- before his wind
	end
	r.fill = set:Lamp(18, RGB(255, 236, 208), 0) -- falls with the chick, under it and toward the lens: its shaded side went dark red and royal blue
	r.lawn = Hero.Floor(set, if env.Phone then { "Lawn1", "Lawn3" } else { "Lawn1", "Lawn2", "Lawn3", "Lawn4" }, RGB(76, 152, 66), RGB(152, 208, 96), 0.42)
	r.clouds = Hero.Clouds(set, { { -58, 34, -120, 1.1 }, { 14, 52, -170, 1.5 }, { 62, 27, -104, 0.8 }, { -20, 24, -210, 1.3 } }, Takes.Tone(env, WHITE))
	r.grass = Hero.Meadow(env, set, 116, { RGB(255, 255, 255), RGB(255, 226, 110), RGB(255, 176, 206) })
	-- the fair weather clouds behind the storm
	for i, c in { { -620, -150, -900, 1.5 }, { 460, -190, -1080, 1.7 }, { 1000, -150, -420, 1.4 }, { -1050, -170, -240, 1.4 }, { -120, -260, -1300, 1.5 } } do
		local at = V(c[1], c[2], c[3])
		set:Put(set:Piece(if i % 2 == 0 then "BankA" else "BankB", { World = "Shared", Scale = c[4], Color = Takes.Tone(env, WHITE) }), CFrame.lookAt(at, V(at.X * 2, at.Y, at.Z * 2)))
	end
	Takes.Far(env)
	Exits.Prepare(env, set, { Kind = "puff", Color = WHITE, Clod = GREEN, Land = "Land" })
	for i = 1, if env.Phone then 4 else 8 do
		r.feathers[i] = { p = set:Piece("Feather", { World = "Shared", Scale = 0.1 + 0.05 * Kit.rnd(i) }), x = 15 * Kit.rnd(i, 1) - 5, z = -2.5 - 6 * Kit.rnd(i, 2), y = 9 * Kit.rnd(i, 3), ph = i * 1.9 } -- behind the chick: none falls across its face
	end
	set:Burst("Gust", {
		{ n = 16, spec = { tex = T.wisp, life = NumberRange.new(0.5, 0.9), size = FXKit.seq({ 3, 7, 9 }), alpha = FXKit.fade(0.35, 0.1, 0.5), speed = NumberRange.new(38, 80), drag = 1.6, orient = Enum.ParticleOrientation.VelocityParallel,
			color = ColorSequence.new(WHITE), light = 0.5, rot = NumberRange.new(0) } },
		{ n = 20, spec = { tex = T.smoke, book = "once", life = NumberRange.new(0.8, 1.4), size = FXKit.seq({ 2, 6, 8 }), alpha = FXKit.fade(0.25, 0.05, 0.6), speed = NumberRange.new(16, 44), drag = 2.2, spread = Vector2.new(75, 75),
			color = ColorSequence.new(WHITE), light = 0.2, influence = 0.6 } },
	})
	set:Burst("Land", {
		{ n = 12, spec = { tex = T.petal, life = NumberRange.new(1, 1.9), size = FXKit.seq({ 0.36, 0.32, 0.2 }), alpha = FXKit.fade(0, 0.05, 0.7), speed = NumberRange.new(8, 18), drag = 2.4, accel = V(0, -6, 0), spin = NumberRange.new(-220, 220),
			spread = Vector2.new(70, 70), color = FXKit.cs(RGB(255, 246, 206), RGB(255, 214, 96)), light = 0, influence = 1 } },
		{ n = 5, spec = { tex = T.dust, life = NumberRange.new(0.4, 0.8), size = FXKit.seq({ 0.9, 2.2, 2.8 }), alpha = FXKit.fade(0.62, 0.06, 0.4), speed = NumberRange.new(5, 11), drag = 3, spread = Vector2.new(85, 85), color = ColorSequence.new(RGB(196, 220, 160)), light = 0, influence = 1 } },
	})
	r.petals = set:Stream("Petals", V(46, 18, 22), { tex = T.petal, life = NumberRange.new(4, 6), size = FXKit.seq({ 0.34, 0.34 }), alpha = FXKit.fade(0, 0.15, 0.8), speed = NumberRange.new(1, 2), accel = V(1, -1.1, -0.4), spin = NumberRange.new(-120, 120),
		color = FXKit.cs(WHITE, RGB(255, 224, 236)), light = 0, influence = 1, shape = Enum.ParticleEmitterShape.Box })
end

function World.Film(env: any, short: boolean)
	local A, C, P = env.Marks.Avatar, env.Marks.Cloud, env.Marks.Pet
	local set, S, r = env.Rare.set, env.Set, env.Rare
	local pet = Hero.Follow(env)
	local x = A.X
	local far = math.max(1, -x / 7)
	local whole = env.Dist(math.max(env.PetSize.Y, 0.62 * math.max(env.PetSize.X, env.PetSize.Z)), 42, 0.5) -- all of the pet (a wide or a long one too: Kit.Hero's rule), with room for its tumble
	local follow = function(): Vector3 -- (both of them: he stands at the left edge)
		return pet() + env.Space:VectorToWorldSpace(V(0.32 * x, 0, 0))
	end
	local h0, hl = Kit.Hero(env, 30, 3, 50, 0.45)
	local h1 = Kit.Hero(env, 16, 4, 50, 0.52)
	local t0, tl = Kit.Two(env, 18, 4, 40, 1.24)
	local t1 = Kit.Two(env, 9, 5, 40, 1.16)
	local GUST = CFrame.lookAt(C, C + V(1, 0.3, -0.8)) * CFrame.Angles(-math.pi / 2, 0, 0) -- away from him, and from the lens
	return PLAN:Film(env, short, {
		Cards = "hero",
		Exits = Exits,
		Arrive = { "pop" },
		Shots = {
			gust = { Grade = { Contrast = 0.04, Saturation = -0.06, In = 0.7 }, Mm = { 34, 24 }, Hand = 0.5, Ease = "InOut", Cam = { V(0.5 * x + 7.5, 1.3, 11.5 * far), V(0.5 * x + 9, 1.8, 14 * far), V(0.5 * x + 13, 5, 25 * far) }, Look = { V(0.5 * x, 2.8, 0), V(0.3 * x, 7, -12) } },
			pop = { Mm = { 46, 42 }, Hand = 0.4, Soft = 0.12, Cam = { V(6.4, 1.6, 1.12 * whole), V(4.2, 1.8, whole) }, Look = follow },
			hero = { Mm = 50, Hand = 0.12, Ease = "Out", Cam = { h0, h1 }, Look = hl },
			two = { Mm = 40, Hand = 0.1, Ease = "Out", Cam = { t0, t1 }, Look = tl },
		},
		Slow = { { "pop", 0.24, Speed = 0.35, For = 0.3, In = 0.08, Out = 0.08 } },
		Cues = {
			{ "gust", 0, Gaze = function()
				return C
			end, Sfx = "WhooshBig", Opts = { Land = 0.3, Volume = 0.9 } },
			{ "gust", 0.1, Act = { "breezeBlow", 0.06 }, Sfx = "WingFlapBig", Do = function()
				env.Wings("beat")
			end },
			{ "gust", 0.3, Do = function()
				env.Plain.Rain(0)
				env.Cloud.Hide()
			end, Sky = Takes.Sky(env, "Morning"), Light = { Takes.Light(env, MORNING), 0.8 }, Sfx = "HitMagic", Opts = { Volume = 0.6 }, Shake = { 0.9, 0.5 } },
			{ "gust", 0.3, Loose = true, Flash = { WHITE, 0.25 }, Do = function()
				env.Cloud.Pop(2)
				set:Fire("Gust", GUST, nil, 1)
				env.Punch(0.08)
			end },
			{ "gust", 0.44, Do = function() -- the puffs part, and there it is (an exit shows it at its own second)
				if not r.exit then
					env.PetShow(true)
					env.PetAir(true)
				end
				env.Face("awe")
			end },
			{ "gust", 0.32, Sfx = "BedSky" },
			{ "gust", 0.36, Sfx = "ClothRush" },
			{ "gust", 0.4, Only = "Whole", Sfx = "CueCalm" },
			{ "gust", 0.5, Sfx = "HarpGliss", Loose = true, Do = function()
				S.Wave(SUN, 0.7, 110)
			end },
			{ "pop", 0, Stay = true, Do = function()
				env.Wings("fold")
			end },
			{ "pop", 0, Gaze = function()
				return (r.petAt or P) + V(0, 1, 0)
			end, Sfx = "SparkleRise", Opts = { Volume = 0.7 } },
			{ "pop", 0.1, Sfx = "PetYelp" },
			{ "pop", 0.6, Do = function()
				env.PetAir(false)
			end, Sfx = "BodyThud", Opts = { Volume = 0.5 }, Shake = { 0.35, 0.2 } },
			{ "pop", 0.6, Loose = true, Sfx = "LandingChime", Do = function()
				set:Fire("Land", P + V(0, 0.2, -1.8), nil, 1) -- behind its feet: the lens sees the chick, not the petals
			end },
			{ "hero", 0.45, Sfx = "PetJoy" },
		},
	})
end

function World.Step(env: any, film: any, dt: number)
	local r, S = env.Rare, env.Set
	local set = r.set
	local w = PLAN:Now(film, env.Short, dt)
	local C, P = env.Marks.Cloud, env.Marks.Pet
	set:Clock(film.Speed)
	if w < BLOW then -- it feels it coming
		local u = Kit.smooth(w, AT.gust, BLOW)
		env.Cloud.Show(env.Color:Lerp(WHITE, u), 0.35 + 0.65 * u)
		env.Cloud.Knock(0.95 * u, 1.6 * u)
	end
	S.Open(Kit.smooth(w, BLOW, AT.pop + 0.3), WHITE)
	local green = Kit.smooth(w, BLOW + 0.1, AT.pop + 0.3)
	S.Paint("Ground", GREEN, green)
	S.Paint("Crater", WHITE, green)
	S.Paint("Rubble", WHITE, green * 0.5)
	S.Paint("Columns", WHITE, green)
	S.Paint("Far", WHITE, green)
	S.Paint("Water", RGB(74, 150, 196), green)
	Hero.Grow(set, r.grass, Kit.seg(w, BLOW + 0.15, AT.pop + 0.4) * 150)
	Hero.Run(env, set, r.lawn, w, Kit.smooth(w, BLOW + 0.15, BLOW + 0.75)) -- the wind goes through the grass in bands
	Hero.Drift(env, set, r.clouds, w, Kit.smooth(w, BLOW + 0.1, AT.pop))
	for i, q in r.puffs do
		local t = w - BLOW - 0.02
		if t > 0 and t < 1.3 then
			local u = 1 - (1 - t / 1.3) ^ 2.6
			set:Put(q.p, CFrame.new(C + q.dir * q.far * u + V(0, 2 * u, 0)) * CFrame.Angles(q.spin * u, i, q.spin * u * 0.7))
			q.p.Part.Transparency = Kit.smooth(t, 0.6, 1.3)
		else
			set:Hide(q.p)
		end
	end
	local own = not Exits.Step(env, set, w - AT.pop)
	local u, land = Kit.seg(w, AT.pop, LAND), if own then LAND else AT.pop + r.exit.Land
	local at = if own then C:Lerp(P, u) + V(0, 2.2 * (1 - u) + 12 * u * (1 - u) + Hero.Bounce(w, LAND, 1.1), 0) else r.petAt or P -- up out of where the cloud was, and down
	r.fill.Light.Brightness = 0.3 * Kit.seg(w, AT.pop - 0.2, AT.pop - 0.1) * (1 - Kit.smooth(w, land, land + 0.5)) -- on before the cut: light shows a frame late
	set:Put(r.fill, CFrame.new(at + V(2, -3, 6)))
	if own and w >= BLOW then -- it hangs where the cloud was; then head over heels at once, so the slow motion has its yelping face and not its soles
		Hero.Place(env, at, nil, if u < 1 then CFrame.Angles(math.pi * 2 * Kit.out(u, 0, 0.9, 2.2), 0, 0.5 * math.sin(u * 7) * (1 - u) + 0.12 * math.sin(9 * w) * (1 - Kit.seg(u, 0, 0.2))) else nil)
	end
	for _, f in r.feathers do -- the pet's cloud lined its nest with them
		if w > AT.pop + 0.2 then
			local t = w - AT.pop
			local y = (f.y - 0.75 * t) % 9
			local at = V(f.x + 1.2 * math.sin(t * 1.1 + f.ph), 0.2 + y, f.z + 0.8 * math.sin(t * 0.8 + f.ph))
			set:Size(f.p, math.max(0.02, Hero.Clear(env, at, 10, true)))
			set:Put(f.p, CFrame.new(at) * CFrame.Angles(1.2 * math.sin(t * 1.3 + f.ph), f.ph + t * 0.7, 1.1 + 0.6 * math.cos(t * 1.7 + f.ph)))
		else
			set:Hide(f.p)
		end
	end
	set:Put(r.petals, CFrame.new(-6, 11, -24)) -- behind the two: one close to the lens was a bare white patch
	set:Rate(r.petals, if w > AT.pop then 12 else 0)
	set:Flush()
end

function World.Clean(env: any)
	Kit.Clean(env)
	env.Rare = nil
end

return World
