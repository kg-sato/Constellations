--!strict
-- Secret: behind the world. The storm is at its loudest when everything stops: the lightning stands in the sky, the rain hangs
-- in the air, there is no sound. The camera walks through it. Only the player can still move; he touches a drop, and a crack
-- runs over the sky. It is a painted shell: it breaks, falls in pieces as large as fields, and behind it is the dark with its
-- stars, and something that opens an eye. The pet's spirit, 400 studs tall, bows to him and pours itself into the small one.
-- With its first breath time runs again and all the hanging rain falls at once.
local Kit = require(script.Parent:WaitForChild("RareWorldKit")) :: any
local FXKit = Kit.FX
local T = FXKit.T
local V = Vector3.new
local RGB = Color3.fromRGB

local PLAN = Kit.Plan({
	{ "stop", 2.6, 1.5 },
	{ "walk", 3.6 },
	{ "blink", 1.7 },
	{ "crack", 2.0 },
	{ "fall", 2.8, 1.6 },
	{ "void", 1.2 },
	{ "eye", 1.6 },
	{ "bow", 2.8 },
	{ "pour", 2.2, 2.2 },
	{ "hero", 2.7, 2.7 },
	{ "two", 2.8, 2.8 },
})
local AT = PLAN.At
local HALT = AT.stop + 1.5 -- the world stops
local TOUCH = AT.blink + 1.0
local SNAP = AT.pour + 1.5
local TALL = 400
local LENS = Vector2.new(0.66, 0.3) -- where the screen itself cracks: shares of the picture
local TEAL, PALE, DEEP = RGB(40, 255, 230), RGB(206, 255, 248), RGB(12, 60, 74)
local CRACK = V(14, 34, 0) -- where the first crack is: degrees right of the horizon's middle, degrees up
-- where the last pieces of the old sky hang in the last two pictures: behind the pet as the lens sees it, turned by (yaw, roll),
-- the last number their size. The engine draws nothing whose middle is about 2370 studs away or more
local HANG = { { V(210, 330, -1200), -24, 14 }, { V(1010, 150, -1300), -40, -26 }, { V(170, 560, -1700), 20, 32 }, { V(-900, 520, -1700), 30, -38 }, { V(860, 525, -1425), -20, 12, 0.75 }, { V(-1125, 195, -1500), 48, 50, 0.75 }, { V(-300, 300, -860), 18, -20 }, { V(560, 470, -960), -32, 24 } }
local WATCH = V(392, 268, -1100) -- and the eye between them, over the edge of the world

-- one light over a whole body: the spirit of a black dragon is as bright as a swan's
local function glow(model: Instance, fill: number): Highlight
	local h = Instance.new("Highlight")
	h.FillColor, h.FillTransparency, h.OutlineColor, h.OutlineTransparency = TEAL, fill, PALE, 0.15
	h.DepthMode = Enum.HighlightDepthMode.Occluded
	h.Adornee = model
	h.Parent = model
	return h
end

local World = { Length = PLAN.Length, Short = PLAN.Short, Settle = AT.two, SettleShort = PLAN.AtShort.two }

function World.Prepare(env: any)
	local set = Kit.Set(env, "Secret")
	Kit.NoFar(env)
	local r: any = { set = set, panes = {}, rain = {}, splash = {}, bolts = {} }
	env.Rare = r
	local A, P = env.Marks.Avatar, env.Marks.Pet
	for i = 1, 46 do
		local p = set:Piece(string.format("Sky%02d", i), { Far = true, Middle = true })
		if p.Part then
			local at, dir = p.Part:GetAttribute("At"), p.Part:GetAttribute("Dir")
			local d = math.sqrt(((dir.X - CRACK.X) * math.cos(math.rad(dir.Y))) ^ 2 + (dir.Y - CRACK.Y) ^ 2)
			p.Part.TextureID = Kit.Art.Picture[if dir.X < 0 then "StormPaneL" else "StormPaneR"] or ""
			table.insert(r.panes, { p = p, at = at, d = d, el = dir.Y, a = Kit.rnd(i, 1), b = Kit.rnd(i, 2), c = Kit.rnd(i, 3) })
		end
	end
	table.sort(r.panes, function(a: any, b: any)
		return a.d < b.d
	end)
	local n = 0
	local old = Instance.new("Model")
	old.Name, old.Parent = "OldSky", set.Folder
	for _, q in r.panes do
		if q.at.Z < -540 and n < #HANG then
			n += 1
			q.hang = HANG[n]
			q.p.Part.Parent = old
		end
	end
	-- a bright broken edge tells them from clouds
	r.edge = glow(old, 1)
	r.edge.Enabled = false
	for i, at in { V(0, 0, 8), V(-34, 2, 46), V(40, 6, -14), V(-52, 4, -36), V(18, 26, 60) } do -- blocks of hanging drops round the scene
		if not (env.Phone and i > 3) then
			table.insert(r.rain, { p = set:Piece("Rain", { Alpha = 0.15 }), at = at, turn = i * 1.7 })
		end
	end
	for i = 1, if env.Phone then 5 else 9 do
		local a = i * 2.4
		r.splash[i] = { p = set:Piece("Splash", { Scale = 0.5 + 0.5 * Kit.rnd(i, 4), Alpha = 0.2 }), at = V(A.X + math.cos(a) * (3 + i * 1.6), 0, A.Z + 3 + math.sin(a) * (3 + i * 1.3)) }
	end
	r.drop = set:Piece("ShardLong", { World = "Supreme", Scale = 0.04, Color = PALE, Alpha = 0.1 }) -- the same cut as the rain's
	for i, c in { { -250, -380, 1.35, 0.3 }, { 230, -400, 1.5, 0.95 }, { 24, -410, 1.2, 1.36 } } do
		r.bolts[i] = { p = set:Piece("Bolt", { Far = true, Scale = c[3], Color = RGB(190, 226, 255) }), at = V(c[1], -6, c[2]), t = AT.stop + c[4] }
	end
	r.cracks, r.cracksOn = set:Picture("Cracks", Vector2.new(330, 330), 3)
	r.split = set:Board(r.cracks, true) -- as long as it lies on the painted sky
	r.eye = set:Piece("Eye", { Far = true, Scale = 5.4 })
	-- the spirit: the pet's own body, as tall as a mountain, light one can see through
	-- a long or a wide one is held to its length, and stands further off, so that all of it is in the picture
	local size: Vector3 = env.PetSize
	local k = math.min(TALL / size.Y, 640 / size.Z, 700 / size.X)
	r.k, r.off = k, math.clamp(math.max(size.X * k / 330, size.Z * k / 300), 1, 1.5)
	r.spirit = env.Twin(k)
	if r.spirit then
		r.ghost = set:Copy(r.spirit) -- solid: the engine draws no Highlight on a see-through part, and the Highlight is what makes it light
		local body = Instance.new("Model")
		body.Name, body.Parent = "Spirit", set.Folder
		for _, p in ipairs(r.ghost) do
			p.to.Parent = body
		end
		glow(body, 0.45)
		glow(r.spirit, 0.45)
	end
	r.streams = {}
	local streams = if env.Phone then 5 else 9
	for i = 1, streams do
		local a, y = (i - 0.5) / streams * 2 - 1, Kit.rnd(i, 17)
		r.streams[i] = set:Ribbon(V(a * 70, 120 + 170 * y, -320 * r.off), V(a * 190, 150 + 90 * y, -200 * r.off), V(a * 44, 74 - 40 * y, -56), P + V(0, env.PetSize.Y * 0.5, 0), { Texture = Kit.Ray, Width = 11 + 12 * Kit.rnd(i, 18), WidthEnd = 2.2, Bright = 1.25, Tiles = 2, Speed = 1.6, Segments = 40, Face = true, Reach = true, Color = ColorSequence.new(TEAL, PALE) })
	end

	set:Burst("Touch", { { n = 14, spec = { tex = T.twinkle, book = "loop", life = NumberRange.new(0.5, 1), size = FXKit.seq({ 0, 0.4, 0 }), alpha = FXKit.fade(0, 0.1, 0.4), speed = NumberRange.new(2, 6), color = FXKit.cs(PALE) } } })
	set:Burst("Ground", { -- a piece of the sky comes down on the plain
		{ n = 14, spec = { tex = T.smoke, book = "once", life = NumberRange.new(1.4, 2.4), size = FXKit.seq({ 30, 74, 96 }), alpha = FXKit.fade(0.3, 0.05, 0.6), speed = NumberRange.new(40, 110), drag = 1.8, spread = Vector2.new(80, 40), color = FXKit.cs(RGB(84, 110, 140)), light = 0.1, influence = 0.7 } },
		{ n = 26, spec = { tex = T.shard, life = NumberRange.new(1.2, 2.4), size = FXKit.seq({ 5, 5, 0 }), alpha = FXKit.fade(0, 0.05, 0.5), speed = NumberRange.new(60, 170), drag = 1, accel = V(0, -90, 0), spin = NumberRange.new(-300, 300), spread = Vector2.new(70, 50), color = FXKit.cs(PALE, TEAL), brightness = 1.6 } },
	})
	set:Burst("Wake", { -- the first breath
		{ n = 1, flash = true, spec = { tex = T.flare, life = NumberRange.new(0.36), size = FXKit.seq({ 10, 40, 14 }), alpha = FXKit.fade(0, 0.1, 0.6), color = FXKit.hot(TEAL) } },
		{ n = 56, spec = { tex = T.star4, life = NumberRange.new(1.2, 2.8), size = FXKit.seq({ 0.3, 1.6, 0.8, 0 }), alpha = FXKit.fade(0, 0.05, 0.5), speed = NumberRange.new(24, 90), drag = 1.8, color = FXKit.cs(PALE, TEAL), brightness = 2.4, spin = NumberRange.new(-90, 90) } },
		{ n = 7, spec = { tex = T.wisp or T.nebula, life = NumberRange.new(1, 1.7), size = FXKit.seq({ 6, 17, 23 }), alpha = FXKit.fade(0.7, 0.1, 0.5), speed = NumberRange.new(18, 44), drag = 1.6, color = FXKit.cs(TEAL, DEEP) } }, -- thin: a pale pet must stand out against them
	})
	set:Burst("Splashes", { { n = 14, spec = { tex = T.spark, life = NumberRange.new(0.3, 0.6), size = FXKit.seq({ 0.5, 0.3, 0 }), alpha = FXKit.fade(0.1, 0.05, 0.4), speed = NumberRange.new(8, 22), accel = V(0, -60, 0), spread = Vector2.new(40, 40), color = FXKit.cs(PALE), brightness = 1.2 } } })
	set:Burst("Land", FXKit.recipe.impact(8, 0.8))
	r.pourDust = set:Stream("Pour", V(130, 240, 60), { tex = T.star4, life = NumberRange.new(0.9, 1.6), size = FXKit.seq({ 0, 7, 0 }), alpha = FXKit.fade(0, 0.1, 0.5), speed = NumberRange.new(4, 14), color = FXKit.cs(PALE, TEAL), brightness = 2, shape = Enum.ParticleEmitterShape.Box })
	r.motes = set:Stream("Motes", V(100, 34, 80), { tex = T.twinkle, book = "loop", life = NumberRange.new(2, 4), size = FXKit.seq({ 0, 0.7, 0 }), alpha = FXKit.fade(0.05, 0.2, 0.4), speed = NumberRange.new(0.2, 1), accel = V(0, 0.8, 0), color = FXKit.cs(PALE, TEAL), shape = Enum.ParticleEmitterShape.Box })
	Kit.Preload(env, { "Void" }, { "Cracks", "StormPaneL", "StormPaneR", "EdgeSecret" })
	set:Edge("EdgeSecret")
	r.lens = set:Lens("Cracks", LENS, 0.9)
end

-- how the spirit stands at second w: rising from behind the plain, then bent down to the player
local function spiritAt(env: any, w: number): CFrame
	local bow = Kit.smooth(w, AT.bow + 0.7, AT.bow + 2.3)
	local rise = Kit.out(w, AT.eye + 0.2, AT.bow + 0.9, 2)
	local x = env.Marks.Pet.X * 0.6
	return CFrame.new(x, -330 * (1 - rise) - 18, (-390 + 40 * bow) * env.Rare.off) * CFrame.Angles(0, math.pi, 0) * CFrame.Angles(math.rad(-34) * bow / env.Rare.off, 0, 0)
end

function World.Film(env: any, short: boolean)
	local A, P = env.Marks.Avatar, env.Marks.Pet
	local set, r = env.Rare.set, env.Rare
	local toPet = (V(P.X, 0, P.Z) - V(A.X, 0, A.Z)).Unit
	local head = Kit.Head(env)
	local mid = Kit.PetMid(env)
	local two, twoLook = Kit.Two(env, 4, -4.3, 30, Kit.Room(env))
	local hero0, heroLook0 = Kit.Hero(env, -30, -1, 26, 0.38)
	local hero1, heroLook1 = Kit.Hero(env, 8, -4.2, 26, 0.46)
	local blink0, blinkLook = Kit.Face(env, V(6.6, -0.5, 4.6), 75, 0.4, V(0.8, -0.6, 0.3))
	local blink1 = Kit.Face(env, V(5.4, -0.5, 5.8), 75, 0.45)
	r.behind = { hero = Kit.Behind(env, hero1, hero0), two = Kit.Behind(env, two) }
	r.far = (two - P).Magnitude
	local far = V(P.X * 0.6, 210, -380)
	return PLAN:Film(env, short, {
		Cards = "hero",
		Faces = true,
		Shots = {
			stop = { Cam = { V(30, 5, 70), V(24, 5.4, 60), V(23, 5.4, 58) }, Look = { V(-6, 22, -60), V(-5, 26, -80) }, Mm = 22, Hand = 0.55, Ease = "Out" },
			walk = { Cam = { A + V(-15, 3.2, 23), A + V(-5, 2.6, 16), A + V(6, 3.2, 12), A + V(11, 4.4, 7) }, Look = { A + V(2, 3.4, 0), head, head }, Mm = { 24, 36 }, Hand = 0.75, Soft = 0.5, Ease = "Linear" },
			blink = { Cam = { blink0, blink1 }, Look = blinkLook, Mm = 75, Soft = 0.65, Hand = 0.08 },
			crack = { Cam = { A + V(-3, 1.2, 14), A + V(-5, 1.6, 17) }, Look = { V(20, 90, -200), V(110, 300, -470) }, Mm = { 24, 18 }, Hand = 0.12 },
			fall = { Cam = { A + V(6, 1.4, 24), A + V(2, 2.4, 34) }, Look = { V(90, 290, -430), V(0, 120, -430) }, Mm = 17, Hand = 0.3, Roll = { 5, -3 } },
			void = { Cam = { V(20, 20, 172), V(8, 24, 196) }, Look = V(0, 34, -60), Mm = 22, Ease = "Linear" },
			eye = { Cam = { A + V(5.4, 2.4, 16), A + V(5.4, 2.8, 18) }, Look = { V(66, 128, -480), V(66, 140, -480) }, Mm = 24, Ease = "Linear" },
			bow = { Cam = { V(-15, 5, 136), V(-9, 3.8, 76) }, Look = { far, V(P.X * 0.5, 96, -250) }, Mm = { 19, 20 }, Hand = 0.1 },
			pour = { Cam = { P + V(-12, 1.8, 30), P + V(6, 2.8, 25) }, Look = { mid + V(0, 26, -30), mid + V(0, 3, -4), mid + V(0, 1.5, 0) }, Mm = { 20, 28 }, Hand = 0.2 },
			hero = { Cam = { hero0, hero1 }, Look = { heroLook0, heroLook1 }, Mm = 26, Ease = "Out", Hand = 0.05 },
			two = { Cam = { two + V(-3.5, 0.3, 0), two }, Look = twoLook, Mm = 31, Ease = "Out", Hand = 0.05 },
		},
		Slow = { { "pour", 1.42, Speed = 0.16, For = 1.2, In = 0.06, Out = 0.1 } },
		Cues = {
			{ "stop", 0, Sfx = "HitThunder1", Shake = { 1.6, 1.4 }, Act = { "brace2", 0.25 }, Do = function()
				env.AvatarAt(CFrame.lookAt(A, A + V(1, 0, 0.35)))
				env.Plain.Rain(1, 1)
				env.Wings("cover")
			end },
			{ "stop", 0.3, Loose = true, Flash = { RGB(210, 232, 255), 0.5 } },
			{ "stop", 0.95, Loose = true, Flash = { RGB(210, 232, 255), 0.6 }, Sfx = "HitThunder2", Shake = { 2.2, 0.55 } },
			{ "stop", 1.36, Loose = true, Flash = { RGB(210, 232, 255), 0.4 } },
			{ "stop", 1.5, Sfx = "TimeStop", Opts = { Volume = 1.4 }, Do = function()
				env.Plain.Rain(1, 0)
				r.held = true
			end },
			{ "stop", 1.52, Sfx = "Hush", Opts = { For = 12, To = 0 } }, -- no sound at all until the crack
			{ "crack", 0, Sfx = "BedVoid", Do = function()
				Kit.OpenView(env, 130)
			end },
			{ "fall", 0, Sfx = "BedVoid", Only = "Short" },
			{ "fall", 0, Sfx = "CueSecret", Land = { "pour", 1.5 } },
			{ "stop", 1.55, Light = { { Brightness = 1.3, Ambient = RGB(92, 116, 146), OutdoorAmbient = RGB(124, 152, 186), AtmosphereDensity = 0.2, AtmosphereColor = RGB(110, 136, 164) }, 0.3 } },
			-- all that is left to hear is his own heart
			{ "walk", 0.3, Sfx = "Heartbeat", Opts = { Volume = 0.34, Speed = 0.7 } },
			{ "walk", 1.5, Sfx = "Heartbeat", Opts = { Volume = 0.4, Speed = 0.7 } },
			{ "walk", 1.7, Act = { "peek", 0.8 }, Do = function() -- he comes out from behind his wings while the lens walks round him
				env.Wings("fold")
			end, Gaze = function()
				return r.dropAt
			end },
			{ "walk", 2.7, Sfx = "Heartbeat", Opts = { Volume = 0.46, Speed = 0.72 } },
			{ "blink", 0.2, Sfx = "Heartbeat", Opts = { Volume = 0.54, Speed = 0.76 } },
			{ "blink", 0.45, Act = { "touch", 0.5 } },
			{ "blink", 1.0, Loose = true, Sfx = "CrystalRing", Opts = { Over = true }, Do = function()
				set:Fire("Touch", r.dropAt or head)
			end },
			{ "crack", 0, Act = { "awe", 0.5 }, Gaze = V(120, 330, -470), Sfx = "HitGlass", Opts = { Volume = 0.6, Speed = 0.6 }, Do = function()
				env.AvatarAt(CFrame.lookAt(A, A + V(1, 0, -0.35)))
				env.Plain.Show(false, "Storm")
				env.Plain.Show(false, "Far")
				env.Plain.Rain(0)
				r.shell = true
			end, Sky = "Void" },
			{ "crack", 0.55, Sfx = "HitGlass", Opts = { Speed = 0.8 }, Shake = { 0.5, 0.3 } },
			{ "crack", 1.0, Sfx = "HitGlass", Opts = { Speed = 0.65, Volume = 1.2 }, Shake = { 0.9, 0.5 } },
			{ "crack", 1.45, Sfx = "HitGlass", Opts = { Speed = 0.5, Volume = 1.3 }, Shake = { 1.4, 0.5 } },
			{ "fall", 0, Sfx = "HitBraam", Gap = true, Shake = { 1.6, 1.2 }, Act = { "gasp", 0.3 } },
			{ "fall", 0.5, Sfx = "WhooshBig", Opts = { Speed = 0.6 } },
			{ "fall", 1.0, Loose = true, Sfx = "HitCrater", Shake = { 2, 0.6 }, Do = function()
				set:Fire("Ground", V(160, 0, -400), nil, 1)
			end },
			{ "fall", 1.5, Loose = true, Sfx = "HitGlass", Opts = { Speed = 0.45, Volume = 1.4 }, Shake = { 2.4, 0.7 }, Do = function()
				set:Fire("Ground", V(-120, 0, -380), nil, 1)
			end },
			{ "fall", 2.0, Loose = true, Sfx = "HitCrater", Shake = { 1.6, 0.6 }, Do = function()
				set:Fire("Ground", V(20, 0, -420), nil, 1)
			end },
			-- the painted pieces keep their light until they are down, else they would fall as black boards
			{ "fall", 1.2, Light = { { Brightness = 1.1, Ambient = RGB(66, 98, 122), OutdoorAmbient = RGB(90, 128, 154), AtmosphereDensity = 0, AtmosphereColor = RGB(60, 120, 140) }, 1.4 } },
			{ "void", 0, Act = { "stand", 0.5 }, Gaze = V(0, 60, -200), Light = { { Brightness = 0.8, Ambient = RGB(34, 66, 84), OutdoorAmbient = RGB(48, 92, 112), AtmosphereDensity = 0, AtmosphereColor = RGB(60, 120, 140) }, 0.9 } },
			{ "eye", 0.1, Sfx = "SpiritCall", Shake = { 0.4, 1 } },
			{ "eye", 0.3, Act = { "leanIn", 0.8 }, Gaze = V(130, 140, -480) },
			{ "bow", 0, Sfx = "ChoirSwell", Act = { "awe", 0.5 }, Gaze = V(10, 260, -380), Do = function()
				if r.spirit then
					env.PetShow(true, r.spirit)
					env.PetPose("stand", 3, r.spirit)
				end
			end, Light = { { Brightness = 1.2, Ambient = RGB(40, 96, 110), OutdoorAmbient = RGB(58, 134, 148) }, 0.8 } },
			{ "bow", 0.75, Sfx = "WhooshLow", Gaze = V(8, 150, -260), Do = function()
				if r.spirit then
					env.PetPose("lean", 3, r.spirit)
				end
			end },
			{ "bow", 1.7, Act = { "kneel", 0.7 }, Sfx = "SpiritCall", Opts = { Volume = 0.6, Speed = 0.8 } },
			{ "pour", 0, Sfx = "RiserReverse", Land = { "pour", 1.46 }, Act = { "stand", 0.5 }, Gaze = function()
				return mid
			end, Do = function()
				env.PetAt(CFrame.lookAt(P, P + V(-0.3, 0, 1)))
				env.PetShow(true)
				env.PetBlack(true, TEAL)
				env.PetPose("sit", 1.4)
				env.AvatarAt(CFrame.lookAt(A, A + toPet + V(0, 0, -0.3)))
				if r.spirit then
					env.PetShow(false, r.spirit)
				end
				r.pouring = true
			end },
			{ "pour", 0.15, Sfx = "WhooshBig" },
			{ "pour", 0.6, Loose = true, Do = function()
				env.Cloud.Pop(1)
			end },
			{ "pour", 1.46, Loose = true, Flash = { PALE, 0.65 }, Sfx = "HitBoom", Shake = { 2.4, 0.9 }, Do = function()
				set:Fire("Wake", mid)
				set:Fire("Land", CFrame.new(P), TEAL, 1.2)
			end },
			{ "pour", 1.46, Sfx = "TimeResume", Gap = true },
			{ "pour", 1.5, Act = { "gustHit", 0.12 }, Do = function()
				env.PetBlack(false)
				env.PetPose("perk", 1.6)
				env.Cloud.Hide()
				r.held = false
			end, Light = { { Brightness = 1.4, Ambient = RGB(56, 98, 116), OutdoorAmbient = RGB(78, 132, 150) }, 0.3 } },
			{ "pour", 1.8, Loose = true, Sfx = "RockDebris", Opts = { Volume = 0.4, Speed = 1.6 }, Do = function()
				local places = {}
				for i = 1, 14 do -- it comes down all over the plain, round the two
					local a = i * 2.4
					places[i] = V(math.cos(a) * (8 + i * 1.7), 0.4, math.sin(a) * (6 + i * 1.3))
				end
				set:FireAll("Splashes", places)
			end },
			{ "hero", 0, Act = { "stand", 0.4 }, Do = function()
				env.PetPose("stand", 2)
				env.PetLook(head)
				env.AvatarAt(CFrame.lookAt(A, A + (toPet + V(0, 0, 0.5)).Unit))
			end },
			{ "hero", 0.6, Sfx = "PetJoy" },
			{ "two", 0, Act = { "coo", 0.6 } },
			{ "two", 0.7, Do = function()
				env.PetPose("nuzzle", 1.8)
			end },
			{ "two", 1.8, Act = { "proud", 0.6 } },
		},
	})
end

function World.Step(env: any, film: any, dt: number)
	local r = env.Rare
	local set = r.set
	local w, shot = PLAN:Now(film, env.Short, dt)
	local A, P = env.Marks.Avatar, env.Marks.Pet
	set:Clock(if w > HALT and w < AT.crack and shot ~= "blink" then 0 else film.Speed)

	-- lightning that strikes and, at the last strike, stays
	for _, b in r.bolts do
		local s = w - b.t
		local on = s > 0 and (w >= HALT or s < 0.09 or (s > 0.14 and s < 0.3))
		if on and w < AT.crack then
			set:Put(b.p, CFrame.new(b.at))
		else
			set:Hide(b.p)
		end
	end

	if w >= HALT and not r.shell then
		env.Set.Open(0.001) -- the storm stands still as well: one that has begun to part no longer moves by itself
	end

	-- the drops that hang; with the first breath they all fall
	local fell = math.max(0, w - SNAP)
	for _, q in r.rain do
		if w >= HALT and fell < 1 then
			-- the touch runs out through it as a shiver
			local s = w - TOUCH - (q.at - A).Magnitude / 90
			local wave = if s > 0 and s < 1.6 then math.sin(s * 34) * math.exp(-s * 3.4) else 0
			set:Put(q.p, CFrame.new(q.at - V(0, 90 * fell * fell + 14 * fell - 0.35 * wave, 0)) * CFrame.Angles(0.02 * wave, q.turn, 0.02 * wave))
		else
			set:Hide(q.p)
		end
	end
	for _, q in r.splash do
		if w >= HALT and w < SNAP then
			set:Put(q.p, CFrame.new(q.at))
		else
			set:Hide(q.p)
		end
	end
	if shot == "walk" or shot == "blink" then -- the one he touches
		local hold = Kit.Head(env, 0.62) + V(2.9, -0.75, 1.9) -- below the chin for the lens, so the face stays free
		if w > AT.blink + 0.7 and w < TOUCH then
			hold = hold:Lerp(Kit.Hand(env) + V(0.1, 0.3, 0.5), Kit.smooth(w, AT.blink + 0.7, TOUCH))
			r.last = hold
		elseif w >= TOUCH then
			hold = (r.last or hold) - V(0, 12 * (w - TOUCH) ^ 2, 0)
		end
		r.dropAt = hold
		local wob = if w >= TOUCH then math.sin((w - TOUCH) * 30) * 0.3 * math.exp(-(w - TOUCH) * 5) else 0
		set:Size(r.drop, V(1 + wob, 1 - wob, 1 + wob))
		set:Put(r.drop, CFrame.new(hold))
	else
		set:Hide(r.drop)
	end

	-- the painted sky: cracks run out from one point, the panes shift, then let go one after the other
	if r.shell and w < AT.void + 0.4 then
		for i, q in r.panes do
			local tc = AT.crack + 0.3 + q.d / 78
			local tf = AT.fall + 0.12 + q.d / 62 + q.a * 0.25
			local jolt = Kit.back(w, tc, tc + 0.16, 3)
			local out = q.at.Unit
			local s = math.max(0, w - tf)
			local at = q.at * (1 + 0.012 * jolt) - out * (26 * math.min(s, 1)) - V(0, 150 * s * s + 10 * s, 0)
			local turn = CFrame.Angles((q.a - 0.5) * (0.05 * jolt + 1.5 * s), (q.b - 0.5) * (0.05 * jolt + 1.1 * s), (q.c - 0.5) * (0.04 * jolt + 1.7 * s))
			if i == 3 then -- one comes down right before the lens
				local g = Kit.into(w, AT.fall + 0.7, AT.fall + 1.9, 1.6)
				if g > 0 then
					at = q.at:Lerp(A + V(26, -150, -46), g)
				end
			end
			if at.Y < -330 then
				set:Hide(q.p)
			else
				set:Put(q.p, CFrame.new(at) * turn)
			end
		end
		local grow = Kit.out(w, AT.crack + 0.25, AT.crack + 1.1, 2)
		local a, e = math.rad(CRACK.X), math.rad(CRACK.Y)
		local at = V(math.sin(a) * math.cos(e), math.sin(e), -math.cos(a) * math.cos(e)) * 610
		if grow > 0 and w < AT.fall + 0.1 then
			set:Size(r.split, grow)
			set:Put(r.split, CFrame.lookAt(at, V(0, 0, 0)))
		else
			set:Hide(r.split)
		end
	else
		set:Hide(r.split)
		local stage: CFrame? = r.behind[shot]
		r.edge.Enabled = stage ~= nil
		for i, q in r.panes do
			local h = q.hang
			if stage and h then
				set:Size(q.p, h[4] or 1)
				set:Put(q.p, stage * CFrame.new(h[1] + V(0, math.sin(w * 0.5 + i * 2) * 8, 0)) * CFrame.Angles(0, math.rad(h[2]) + w * 0.03, math.rad(h[3]) + math.sin(w * 0.3 + i) * 0.05))
			else
				set:Hide(q.p)
			end
		end
		if w > SNAP then -- the first breath splits the ground as well, and the other side shines through
			set:Lay(r.cracks, P, 2.4 * r.far * Kit.out(w, SNAP, SNAP + 0.6, 3), 0.6)
			r.cracksOn[1].ImageColor3 = TEAL
			r.cracksOn[1].ImageTransparency = 0.2 + 0.2 * math.sin(w * 3)
		end
	end

	-- the eye in the dark. At the end it opens once more, far off, and keeps watch over the two
	local far: CFrame? = r.behind[shot]
	if shot == "eye" or far then
		local first, shut = AT.eye + 0.25, AT.eye + 1.22
		if far then
			first, shut = AT.hero + 0.9, AT.two + 1.4
		end
		local open = Kit.back(w, first, first + 0.5, 1.1) * (1 - 0.9 * math.max(0, 1 - math.abs(w - shut) / 0.13))
		set:Size(r.eye, V(1, math.max(0.02, open), 1))
		if w < first then
			set:Hide(r.eye)
		elseif far then
			set:Put(r.eye, far * CFrame.new(WATCH + V(math.sin(w * 0.7) * 6, math.sin(w * 0.9) * 4, 0)) * CFrame.Angles(0.14, -0.42, 0))
		else
			set:Put(r.eye, CFrame.new(130 + math.sin(w * 1.5) * 4, 150, -500) * CFrame.Angles(0, -0.24, 0))
		end
		if r.eye.Part then
			r.eye.Part.Color = if far then RGB(112, 112, 112) else RGB(255, 255, 255) -- dimmer behind the pet: it must not outshine it
		end
	else
		set:Hide(r.eye)
	end

	-- the spirit, and how it runs down into the small one
	if r.spirit and (shot == "bow" or not r.stood) then -- a short film has no bow: there it only stands where the pouring begins
		r.stood = true
		env.PetAt(spiritAt(env, if shot == "bow" then w else AT.pour), r.spirit)
	end
	local pour = Kit.smooth(w, AT.pour + 0.1, SNAP)
	if r.ghost then
		local feet = spiritAt(env, AT.pour)
		if r.pouring and w < SNAP then
			local k = Kit.lerp(1, 1 / r.k, pour ^ 0.7)
			local base = feet:Lerp(CFrame.lookAt(P, P + V(-0.3, 0, 1)), Kit.into(w, AT.pour + 0.1, SNAP, 1.5))
			set:Giant(r.ghost, base, feet, k)
		else
			set:HideCopy(r.ghost)
		end
	end
	for i, s in r.streams do
		local t = AT.pour + 0.05 + i * 0.11
		set:Unroll(s, if r.pouring and w < SNAP + 0.1 then Kit.into(w, t, t + 0.75, 1.5) else 0, Kit.into(w, t + 0.28, t + 0.95, 1.5))
	end
	set:Put(r.pourDust, CFrame.new(P.X * 0.6, Kit.lerp(190, 20, pour), Kit.lerp(-330 * r.off, -20, pour)))
	set:Rate(r.pourDust, if r.pouring and w < SNAP then 90 else 0)
	set:Put(r.motes, CFrame.new(0, 13, 0))
	set:Rate(r.motes, if w > AT.void then 22 else 0)
	-- the last blow goes through the screen: the glass in front of the film cracks, bars and all, and drops out of the picture.
	-- What stays of the bars is a broken edge
	local s, drop = w - AT.crack - 1.45, math.max(0, w - AT.fall - 0.12)
	r.lens.Visible = s >= 0 and drop < 0.85
	if r.lens.Visible then
		local wide = if s < 0.1 then 0.55 elseif s < 0.3 then 1.0 else 1.55
		r.lens.Size = UDim2.fromScale(wide, wide)
		r.lens.Position = UDim2.fromScale(LENS.X - 0.03 * drop, LENS.Y + 2.6 * drop * drop)
		r.lens.Rotation = 9 * drop
	end
	set:Grow(Kit.back(w, AT.fall + 0.12, AT.fall + 0.3, 3), 0.27)
	set.Reach = 480
	set:Flush(film)
end

function World.Clean(env: any)
	Kit.Clean(env)
	env.Rare = nil
end

return World
