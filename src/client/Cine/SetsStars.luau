--!nocheck
-- Cine/SetsStars (2026-12-23; made anew 2026-12-28 on Cine/WingStage; docs/SET_FILMS.md "6 Galaxy Starlight"): "The drawing". One place, a ravine
-- between the crags of section 6 under the stars; at its end, as large as the sky, a drawing of a pair of wings that is out. He floats in head down, turns
-- over, and walks across small star stones that light up under his feet, to a small star: nose to nose. It laughs and flies along the drawing, and line
-- by line the drawing lights up in gold. A likeness of it comes down onto his back and fills with galaxy: his wings.
local Lighting = game:GetService("Lighting")
local FXKit = require(script.Parent.Parent:WaitForChild("Flight"):WaitForChild("FXKit"))
local Shine = require(script.Parent.Parent:WaitForChild("Flight"):WaitForChild("Shine"))
local Sets = require(script.Parent:WaitForChild("Sets"))
local WingStage = require(script.Parent:WaitForChild("WingStage"))

local TX, R = FXKit.T, FXKit.recipe
local V, CF, ANG, rad, rgb = Vector3.new, CFrame.new, CFrame.Angles, math.rad, Color3.fromRGB
local smooth, span = Sets.Smooth, Sets.Span
local WHITE, UP = Color3.new(1, 1, 1), Vector3.yAxis
local GOLD, LIT, SOFT = rgb(255, 176, 60), rgb(255, 226, 150), rgb(196, 160, 255)
local CORE = rgb(226, 164, 92) -- the lines: neon shows it half as bright again, a pale gold and no lemon
local AIR = Sets.Section(6, { ClockTime = 14.6, Brightness = 1.6, Ambient = rgb(148, 104, 206), OutdoorAmbient = rgb(156, 112, 216) }) -- the light of section 6 with a sun, so more violet in the shadows
local ABOUT, AWAY = ANG(0, math.pi, 0), CF(0, -600, 0)

WingStage.Poses({
	starsSleep = { Waist = { -12, 0, 5 }, Neck = { -20, 6, 16 }, LArm = { 15, -4, 47 }, RArm = { 12, 4, -50 }, LElbow = { 64 }, RElbow = { 58 }, LLeg = { 22, 0, 7 }, RLeg = { 6, 0, -6 }, LKnee = { -62 }, RKnee = { -14 } },
	starsWake = { Waist = { 12, 14 }, Neck = { 22, 10 }, LArm = { 74, 0, -92 }, RArm = { -12, 0, 108 }, LElbow = { 16 }, RElbow = { 22 }, LLeg = { 56, 0, -22 }, RLeg = { -30, 0, 26 }, LKnee = { -70 }, RKnee = { -20 } },
	starsLand = { RootDrop = 0.3, Waist = { -14 }, Neck = { 8 }, LArm = { 26, 0, -86 }, RArm = { 26, 0, 86 }, LElbow = { 14 }, RElbow = { 14 }, LLeg = { 62, 0, -16 }, RLeg = { 50, 0, 16 }, LKnee = { -92 }, RKnee = { -84 } },
	-- from stone to stone, his arms out as on a beam
	starsStepA = { Waist = { -4, 8, 6 }, Neck = { -10, -6, -4 }, LArm = { 4, 0, -96 }, RArm = { 4, 0, 74 }, LElbow = { 12 }, RElbow = { 20 }, LLeg = { 58, 0, -4 }, RLeg = { -16, 0, 3 }, LKnee = { -52 }, RKnee = { -10 } },
	starsStepB = { Waist = { -4, -8, -6 }, Neck = { -10, 6, 4 }, LArm = { 4, 0, -74 }, RArm = { 4, 0, 96 }, LElbow = { 20 }, RElbow = { 12 }, LLeg = { -16, 0, -3 }, RLeg = { 58, 0, 4 }, LKnee = { -10 }, RKnee = { -52 } },
	-- nose to nose: he leans forward, his hands behind him; then it has bumped him
	starsNose = { Root = { -8 }, RootDrop = 0.04, Waist = { -20 }, Neck = { 20 }, LArm = { -46, 0, -16 }, RArm = { -46, 0, 16 }, LElbow = { 34 }, RElbow = { 34 }, LLeg = { 14, 0, -7 }, RLeg = { 2, 0, 7 }, LKnee = { -10 }, RKnee = { -6 } },
	starsJoy = { Waist = { 10 }, Neck = { 10, 8, -8 }, LArm = { 34, 0, -84 }, RArm = { 34, 0, 80 }, LElbow = { 50 }, RElbow = { 50 }, LLeg = { 4, 0, -10 }, RLeg = { 14, 0, 9 }, LKnee = { -8 }, RKnee = { -28 } },
	starsHold = { Waist = { 12, 0, -5 }, Neck = { 12, 6, -5 }, LArm = { 10, 0, -110 }, RArm = { -8, 0, 62 }, LElbow = { 14 }, RElbow = { 30 }, LLeg = { 30, 0, -10 }, RLeg = { -14, 0, 11 }, LKnee = { -68 }, RKnee = { -28 } },
})

-- the drawing: the heart and one wing. Out, up, back (studs of his own pair, from its Root); the bone of the wing the star rides on; its place in that
-- bone's axes; true = a small one, on the skin between two fingers
local STARS = {
	{ 0, -0.1, 0.2 }, { 1.39, 1.06, 0.3, "Arm", V(0, 1.35, 0.1) }, { 2.71, 2.97, 1.21, "Fore", V(-0.25, 2.36, 0.79) }, { 3.77, 3.07, 0.55, "F1_1", V(-0.15, 1.19, 0.1) }, { 3.88, 2.71, 0.43, "F1_1", V(0.19, 1.11, -0.09), true },
	{ 6.11, 3.21, 0.99, "F1_2", V(-0.05, 1.6, 0.1) }, { 5.73, 1.99, 0.89, "Web1", V(0.81, 0.25, -0.07), true }, { 7.42, 1.64, 1.25, "F1_3", V(0.08, 1.87, -0.1) }, { 6.4, 0.88, 1.11, "F2_2", V(-0.71, 1.14, -0.12), true },
	{ 7.52, -0.09, 1.46, "F2_2", V(-0.65, 2.67, -0.12) }, { 5.7, -0.87, 1.24, "F3_2", V(-0.99, 1.56, -0.06), true }, { 6.4, -1.92, 1.41, "F3_2", V(-1.18, 2.82, -0.16) }, { 3.8, -2.48, 0.98, "F4_2", V(-0.7, 2.38, -0.13), true },
	{ 3.17, -2.9, 0.92, "F4_2", V(-0.05, 2.76, -0.12) },
}
local N = #STARS
local SKY, SKY_K = CF(0, 36, -60) * ABOUT, 12.5 -- where the drawing hangs and how many times his own pair it is
local STONES = { { 0, 44, 2.9 }, { 0.9, 39.3, 2 }, { -0.9, 34.7, 2.1 }, { 0.9, 30, 2 }, { -0.9, 25.3, 2.1 }, { 0.9, 20.7, 2 }, { 0, 16, 3 }, { -1.2, 9.4, 2.1 }, { 0, 2.9, 2.6 } } -- x, z, how large: he is on each 0.3 s after the one before

-- the sky is painted all round; this turns it so that the spot at `az` degrees from -Z toward +X, `el` degrees up and leaning `lean` stands where `way` points
local function painted(way, az, el, lean)
	local a, e, q = rad(az), rad(el), rad(lean)
	local f = V(math.sin(a) * math.cos(e), math.sin(e), -math.cos(a) * math.cos(e))
	local c = CFrame.lookAlong(Vector3.zero, f)
	local x, y, z = (CFrame.lookAlong(Vector3.zero, way).Rotation * CFrame.lookAlong(Vector3.zero, f, c.UpVector * math.cos(q) + c.RightVector * math.sin(q)):Inverse()):Inverse():ToOrientation()
	return -V(math.deg(x), math.deg(y), math.deg(z))
end
local DARK, ROAD = painted(V(0, 0.15, -1), 0, 82, -25), painted(V(0.7, 0, 0.7), 34, 57, 0)

local parts, places = {}, {}
local function put(p, cf)
	table.insert(parts, p)
	table.insert(places, cf)
end
local function settle()
	if #parts > 0 then
		workspace:BulkMoveTo(parts, places, Enum.BulkMoveMode.FireCFrameChanged)
		table.clear(parts)
		table.clear(places)
	end
end
local function place(q, k) -- star q of a drawing k times as large as his pair, from its Root
	local s = STARS[q.i]
	return V(q.side * s[1], s[2], s[3]) * k
end
local function line(w, l, from, to, thick)
	local d = to - from
	l.Size = V(d.Magnitude, thick, thick)
	put(l, w.Space * CFrame.lookAt((from + to) / 2, to, if math.abs(d.Unit.Y) > 0.98 then Vector3.xAxis else UP) * ANG(0, math.pi / 2, 0))
end

local function build(w)
	local S = {}
	local function star(name)
		local m = w.Prop(name, AWAY)
		local p = m:FindFirstChildWhichIsA("BasePart", true)
		p.Parent = w.Folder
		m:Destroy()
		return p
	end
	local function bar()
		local p = Instance.new("Part")
		p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow, p.Shape = true, false, false, false, false, Enum.PartType.Cylinder
		p.Material, p.Color, p.Size, p.CFrame, p.Name, p.Parent = Enum.Material.Neon, CORE, Vector3.one, w.Space * AWAY, "Line", w.Folder
		return p
	end
	-- the drawing twice: the great one in the sky, and the likeness that comes down to him. Its stars: the heart, one wing, the other wing
	S.star, S.line = {}, {}
	for side = 1, -1, -2 do
		for i = if side == 1 then 1 else 2, N do
			table.insert(S.star, { i = i, side = side, dim = star("StarsStarDim"), lit = star("StarsStar"), own = star("StarsStar") })
		end
	end
	S.unit = S.star[1].lit.Size / 2 -- a star's size at a radius of 1
	for _, q in S.star do
		q.dim.Material = Enum.Material.Neon -- out, but to be seen
	end
	for side = 0, 1 do
		for i = 1, N do -- from the heart along the wing and back to the heart
			local function at(j)
				return if j % N == 1 then 1 else (j - 1) % N + 1 + side * (N - 1)
			end
			local glow = w.Flow({ From = V(-1, 0, 0), To = V(1, 0, 0), W0 = 5, Speed = 0, Tile = 400, Alpha = 0.45, Tex = TX.beamSoft })
			-- before it is lit there is only star dust along it; the likeness has a glow of its own
			local dust = w.Flow({ From = V(-1, 0, 0), To = V(1, 0, 0), W0 = 2, Speed = 0.05, Tile = 2, Alpha = 0.2, Tex = TX.star4 })
			local own = w.Flow({ From = V(-1, 0, 0), To = V(1, 0, 0), W0 = 2, Speed = 0, Tile = 400, Alpha = 0.3, Tex = TX.beamSoft })
			glow.Color, glow.Enabled, dust.Color, own.Color, own.Enabled = ColorSequence.new(GOLD), false, ColorSequence.new(SOFT), ColorSequence.new(GOLD), false
			local l = { a = at(i), b = at(i + 1), n = i, sky = bar(), own = bar(), glow = glow, dust = dust, ownGlow = own }
			l.sky.Transparency = 1
			table.insert(S.line, l)
		end
	end
	S.stones = {}
	for i, q in STONES do -- they lean to the lens a little, so that one sees that they are stars
		local m = w.Prop("StarsStone", CF(q[1], -0.05, q[2]) * ANG(rad(11), 0, 0) * ANG(0, i * 0.7, 0), 1.2 * q[3])
		local s = { rim = Sets.Parts(m, "GlowRim"), heart = Sets.Parts(m, "GlowHeart"), top = {}, wide = 2.6 * q[3] }
		for _, p in Sets.Parts(m) do
			if not p.Name:find("Glow", 1, true) then
				table.insert(s.top, p)
			end
		end
		-- its glow lies flat under it: one that turns to the lens would cut through his legs
		s.halo = w.Flow({ From = V(q[1] - s.wide, -0.5, q[2]), To = V(q[1] + s.wide, -0.5, q[2]), Side = Vector3.zAxis, W0 = 2 * s.wide, Speed = 0, Tile = 2 * s.wide, Tex = TX.glow })
		S.stones[i] = s
	end
	S.spark = star("StarsStar") -- what runs along the other wing while the small star runs along the first
	S.spark.Size = S.unit * 2.6
	S.guide = w.Prop("StarsGuide", AWAY)
	S.eyes, S.shut = Sets.Parts(S.guide, "Eyes")[1], Sets.Parts(S.guide, "Shut")[1]
	S.shine = Shine.Halo(S.eyes, { Color = GOLD, Size = 3, Alpha = 0.6 })
	S.trail = w.Emitter(CF(), V(1, 1, 1), { tex = TX.twinkle, book = "loop", rate = 80, life = NumberRange.new(0.5, 1), size = FXKit.seq({ 1.3, 0.9, 0 }, 0.4), alpha = FXKit.fade(0, 0.05, 0.6), speed = NumberRange.new(0.3, 2), color = FXKit.cs(WHITE, LIT, GOLD) }) -- what the likeness loses on its way down
	S.tail = w.Emitter(CF(), V(1, 1, 1), { tex = TX.twinkle, book = "loop", rate = 40, life = NumberRange.new(0.5, 0.9), size = FXKit.seq({ 1.6, 1.1, 0 }, 0.4), alpha = FXKit.fade(0, 0.05, 0.6), speed = NumberRange.new(0.5, 3), color = FXKit.cs(WHITE, LIT, GOLD) })
	-- the ravine, the section's own crags on both sides of the drawing and behind the lens, a planet, coloured mist far behind the drawing
	w.Prop("StarsLand", CF())
	S.behind = {}
	for i, q in { V(-152, -8, -62), V(152, -12, -62), V(112, 2, 118) } do
		local crag = w.Prop("NebulaCrag", CFrame.lookAt(q, V(q.X * 0.12, q.Y, if i == 3 then 0 else -50)), 0.7)
		if i == 3 then -- only the picture nose to nose looks that way
			S.behind[1] = crag
		end
	end
	S.planet = { w.Prop("FacetedPlanet", CF(6, 108, -170) * ANG(rad(80), 0, rad(-16)), 1) }
	for _, o in { { V(-300, -90, -200), V(300, 96, -200), 190, rgb(92, 48, 214), 0.25 }, { V(-300, -40, -210), V(280, 40, -210), 120, rgb(214, 66, 200), 0.45 } } do
		for i = 1, 2 do -- from the middle out to nothing: no edge
			w.Flow({ From = o[1]:Lerp(o[2], 0.5), To = o[i], W0 = o[3], W1 = o[3] * 0.8, Speed = 0, Tile = 400, Alpha = o[5], Fade = 1, Tex = TX.beamSoft }).Color = ColorSequence.new(o[4])
		end
	end
	local dust = Sets.Parts(w.Prop("StarsDust", CF(0, 20, -120), 0.6))[1]
	dust.Color = rgb(206, 196, 255)
	S.key, S.gold = w.Light(40), w.Light(12)
	S.key.Color, S.gold.Color = rgb(226, 214, 255), GOLD
	return S
end

-- the great drawing where the picture wants it
local function hang(w, root, k)
	local S, at = w.Set, {}
	for i, q in S.star do
		at[i] = root * place(q, k)
		local r = k * (if q.i == 1 then 0.38 elseif STARS[q.i][6] then 0.19 else 0.3)
		q.dim.Size, q.lit.Size = S.unit * r, S.unit * r * 1.15
		put(q.dim, w.Space * CF(at[i]))
		put(q.lit, w.Space * CF(at[i]))
	end
	for _, l in S.line do
		line(w, l.sky, at[l.a], at[l.b], 0.065 * k)
		l.glow.Attachment0.Position, l.glow.Attachment1.Position = at[l.a], at[l.b]
		l.glow.Width0, l.glow.Width1 = 0.6 * k, 0.6 * k
		l.dust.Attachment0.Position, l.dust.Attachment1.Position = at[l.a], at[l.b]
		l.dust.Width0, l.dust.Width1, l.dust.TextureLength = 0.17 * k, 0.17 * k, 0.17 * k
	end
	settle()
	w.at = at
end

return WingStage.New({
	Slot = "Stars", Tier = 6, Build = build,
	Sky = 4, Haze = AIR.Haze, Light = AIR.Light, Grade = AIR.Grade, Cloud = rgb(120, 104, 214), Dust = SOFT, -- a navy sky with a road of block stars and a ringed planet; the drawing's own sky is full of painted gold lines
	Bed = "BedStars", Cue = "CueStars", Sound = { land = "StarPing", grab = "StarPing", answer = "GlideShimmer" },
	Pose = { arrive = "starsSleep", land = "starsLand", walkA = "starsStepA", walkB = "starsStepB", reach = "starsNose", mine = "starsJoy", leap = "starsWake", hang = "starsHold" },
	WalkStep = 0.3,
	Arrive = function(u) -- head down, then he turns over
		return CF(0, 15 * (1 - u) ^ 1.2 + 3, 44) * ANG(0, 0, math.pi * (1 - smooth(span(u, 0.35, 0.9)))) * CF(0, -3, 0)
	end,
	Walk = { V(0, 0, 44), V(0, 0, 16) }, Touch = CF(0, 0, 2.9), Floor = V(0, 0, 16), Hang = V(0, 30, 23),
	Grow = { From = { V(-20, 34, -40), V(20, 34, -40) }, Colors = { LIT, GOLD, SOFT }, Tint = rgb(120, 60, 220), Each = function(e, u) -- it fills with galaxy from the lines inwards
		e.p.Transparency = 1 - (1 - (e.trans or 0)) * smooth(u / 0.32)
	end },
	Shots = function(w, K, chest)
		local function rise() -- the lens looks after him on his way up
			local y = w.Me.Feet.Position.Y - w.Space.Y
			return w.P(-4.6 - 0.033 * y, 15 + 0.57 * y, 20)
		end
		return {
			arrive = { Cam = { V(8, 3, 60), V(6.4, 3.8, 57.5) }, Look = if w.Calm then V(0, 7, 44) else function() -- his middle: he hangs head down at first
				return w.Me.Feet * V(0, 3.4, 0)
			end, Mm = { 21, 27 }, Soft = 0.1, Hand = 0.15 },
			cross = { Cam = { V(12, 10, 70), V(8, 8, 63) }, Look = { V(0, 22, -30), V(0, 20, -30) }, Mm = { 20, 21 }, Hand = 0.06 },
			touch = { Cam = { V(-7, 4.9, -4.4), V(-6.2, 4.7, -3.6) }, Look = { V(0.3, 3.7, 1.6), V(0.3, 3.8, 1.6) }, Mm = { 21, 24 }, Hand = 0.1 },
			answer = { Cam = { V(-10, 3, 38), V(-6, 4, 43) }, Look = { V(0, 24, -44), V(0, 23, -44) }, Mm = { 19, 20 }, Hand = 0.15 },
			grow = { Cam = { V(-6, 2.6, 31), V(-1.6, 3.4, 35) }, Look = { V(0, 6.4, 16), V(0, 7.6, 16) }, Mm = { 24, 20 }, Hand = 0.1 },
			hero = { Cam = { V(-8, 21, 46), V(-8.8, 24, 49) }, Look = rise, Mm = { 24, 26 }, Hand = 0.08, Ease = "Out" },
		}
	end,
	Cues = function(w, K, cue, sound, pose)
		pose(K.land * 0.4, "starsWake", 0.3)
		for i, q in STONES do -- the star he steps on throws a ring
			if i ~= 8 then
				cue(if i == 1 then K.land elseif i == #STONES then K.touch elseif i == 7 then K.answer + 0.38 else K.cross + 0.3 * (i - 1), { Do = function()
					w.FX.Ring({ At = w.P(q[1], 0.1, q[2]), R0 = q[3], R1 = 3.6 * q[3], Sec = 0.55, H = 0.5, Color = GOLD })
				end })
			end
		end
		for i = 2, #STONES - 2 do
			sound(K.cross + 0.3 * (i - 1), "StarPing", { Pitch = 0.7 + 0.12 * i, Volume = 0.35 })
		end
		cue(K.grab, { Do = function()
			w.FX.Burst("StarsBoop", function()
				return FXKit.layers(R.embers(8, 14), R.twinkles(5))
			end, CF(w.nose), GOLD, 0.6)
		end })
		sound(K.answer + 0.2, "StarLine", { For = K.grow - K.answer - 0.2 })
		cue(K.grow - 0.1, { Sfx = "StarPing", Opts = { Pitch = 0.75 }, Do = function() -- the last line: it is whole
			w.FX.Burst("StarsWhole", function()
				return FXKit.layers(R.twinkles(18), Sets.Core(16, 4))
			end, w.Space * SKY, GOLD, 2.4)
		end })
		for _, e in w.new.all do
			e.due = 0.5
		end
	end,
	Step = function(w, T, K)
		local S, me = w.Set, w.Me
		me.Grounded = T >= K.land
		me.Extra = if T >= K.touch and T < K.answer then { Waist = V(rad(5 * math.sin(math.pi * span(T, K.grab, K.grab + 0.24))), 0, 0) } else nil
		for i, q in S.stones do
			local t = if i <= 7 then K.cross + 0.3 * (i - 1) - 0.04 elseif i == #STONES then K.touch else -99 -- each is lit while he stands on it
			local on = T >= t and T < t + (if i == #STONES then K.answer - K.touch else 0.6) or i == 7 and T >= K.answer + 0.36
			local flash = if on then math.max(0, 1 - (T - math.max(t, 0)) / 0.3) else 0
			local lit = if on then 1 elseif T >= t + 0.6 and t > 0 then 0.45 * (1 - smooth(span(T, t + 0.6, t + 1.1))) else 0
			if lit ~= q.was or flash > 0 then
				q.was = lit
				Sets.Paint(q.rim, rgb(84, 70, 214):Lerp(rgb(214, 122, 30), lit))
				Sets.Paint(q.heart, rgb(112, 98, 222):Lerp(rgb(236, 176, 84), lit))
				Sets.Paint(q.top, WHITE:Lerp(rgb(255, 214, 150), lit))
				q.halo.Color, q.halo.Transparency = ColorSequence.new(rgb(130, 90, 255):Lerp(GOLD, lit)), NumberSequence.new(0.65 - 0.35 * lit - 0.3 * flash)
			end
		end
		w.Show(S.behind, T >= K.touch and T < K.answer)
		local last = T >= K.up - 0.05
		if w.last ~= last then
			w.last = last
			hang(w, if last then AWAY else SKY, SKY_K) -- its light is on his back now: in the last picture nothing hangs behind him
			w.Show(S.planet, not last)
		end
		-- from the heart along both wings at once, and back to the heart
		local from, step = K.answer + 0.2, (K.grow - 0.08 - K.answer - 0.2) / N
		w.along = (T - from) / step
		for i, q in S.star do
			local on = T >= from + (q.i - 1) * step
			q.lit.Transparency, q.dim.Transparency = if on then 0 else 1, if on then 1 else 0
		end
		for _, l in S.line do
			local on = w.along >= l.n
			if on ~= l.on then
				l.on, l.glow.Enabled, l.dust.Enabled = on, on, not on
				l.sky.Transparency = if on then 0 else 1
			end
		end
	end,
	Late = function(w, T, K)
		local S, me, space = w.Set, w.Me, w.Space
		local close = T >= K.touch and T < K.answer - 0.14
		Lighting.FilmSky.SkyboxOrientation = if close then ROAD else DARK

		---------------------------------------------------------------- the small star
		local head, ahead = me.Head.Position, me.Torso.CFrame.LookVector * V(1, 0, 1)
		w.nose = head + ahead.Unit * 0.8
		local at, look, size, laughs = nil, head, 0.75, false
		if T < K.answer - 0.1 then
			local near = smooth(span(T, K.grab - 0.4, K.grab)) - 0.45 * smooth(span(T, K.grab, K.grab + 0.2)) -- it comes up to him, bumps his nose, and laughs at us
			at = (if T < K.touch then w.P(0, 5.2, -0.6) else head + V(0, -0.05, 0) + ahead.Unit * (2.9 - 1.75 * near)) + UP * 0.12 * math.sin(T * 7)
			laughs = T > K.grab + 0.1
			if T >= K.touch then -- turned half to us from the first, so that we see its face too; then all of it
				local lens = (workspace.CurrentCamera.CFrame.Position - at).Unit
				look = at + (head - at).Unit:Lerp(lens, 0.62 + 0.38 * smooth(span(T, K.grab + 0.08, K.grab + 0.3))) * 5
			end
		elseif w.along < N then
			local i = math.floor(math.max(w.along, 0)) + 1
			local u = smooth(span(T, K.answer - 0.1, K.answer + 0.2))
			at = if w.along < 0 then (w.P(0, 5.2, 0.6)):Lerp(space * w.at[1], u) + UP * 14 * math.sin(math.pi * u) else space * w.at[S.line[i].a]:Lerp(w.at[S.line[i].b], w.along % 1)
			look, size = workspace.CurrentCamera.CFrame.Position, 0.75 + 3 * u
			if w.along >= 0 then
				put(S.spark, space * CF(w.at[S.line[i + N].a]:Lerp(w.at[S.line[i + N].b], w.along % 1)) * ANG(0, 0, 9 * T))
			end
		else -- it comes down with the likeness and stays beside him
			local u = smooth(span(T, K.grow - 0.05, K.grow + 0.8))
			at = (space * w.at[1]):Lerp(me.Feet * V(-10, 6.6 + 0.25 * math.sin(T * 3), 0), if w.last then 1 else u)
			look, size, laughs = workspace.CurrentCamera.CFrame.Position, 3.75 - 2.7 * u, T > K.hero + 0.9 and T < K.hero + 1.6
			put(S.spark, space * AWAY)
		end
		if math.abs(size - S.guide:GetScale()) > 0.01 then
			S.guide:ScaleTo(size)
		end
		S.guide:PivotTo(CFrame.lookAt(at, look))
		S.shine.Size(3.4 * size)
		S.eyes.Transparency, S.shut.Transparency = if laughs then 1 else 0, if laughs then 0 else 1
		S.tail.Parent.CFrame, S.tail.Enabled = CF(at), not w.Calm and T >= K.answer and T < K.grow + 0.5 -- near the lens it would hide him

		---------------------------------------------------------------- the likeness: every star flies from the sky to its place on his back
		local own = T >= K.grow - 0.1 and T < K.hero + 0.35 -- on his way up it stays on the pair he wears, and goes out there
		if own or w.own then
			w.own = own
			local back, where = me.Torso.CFrame * w.new.Attach, {}
			local worn = if T >= K.up then me.Wings else nil
			local root, k = worn and (worn.PrimaryPart or worn:FindFirstChild("Root")), if worn then worn:GetScale() / w.new.Model:GetScale() else 1
			local out = smooth(span(T, K.hero - 0.1, K.hero + 0.35))
			for i, q in S.star do
				local s = STARS[q.i]
				local u = smooth(span(T, K.grow - 0.1, K.grow + 0.8))
				local rest = s[4] and Sets.OnBone(worn or w.new.Model, (if q.side > 0 then "WingR_" else "WingL_") .. s[4], V(q.side * s[5].X, s[5].Y, s[5].Z - 0.3), k)
				if rest and root then -- (what is welded to him is where he was a frame ago)
					rest = back * root.CFrame:PointToObjectSpace(rest)
				end
				rest = rest or back * place(q, k)
				where[i] = w.at[i]:Lerp(space:PointToObjectSpace(rest), u)
				q.own.Transparency = out
				if own then
					q.lit.Transparency = smooth(span(T, K.grow - 0.1, K.grow + 0.12))
					q.dim.Transparency = 1 - q.lit.Transparency
				end
				q.own.Size = S.unit * ((if s[6] then 0.14 else 0.22) * (SKY_K + (1 - SKY_K) * u))
				put(q.own, if own then space * CF(where[i]) * ANG(0, 0, 4 * (1 - u)) else space * AWAY)
			end
			-- the light itself comes down: what it leaves in the sky is star dust again, so that no line is seen twice
			local gone, high = if own then smooth(span(T, K.grow - 0.1, K.grow + 0.12)) else 0, 1 - smooth(span(T, K.grow - 0.1, K.grow + 0.8))
			for _, l in S.line do
				l.sky.Transparency, l.glow.Transparency, l.dust.Enabled = gone, NumberSequence.new(0.45 + 0.55 * gone), gone > 0.5
				l.ownGlow.Enabled = own and out < 1
				l.own.Transparency, l.ownGlow.Transparency = out, NumberSequence.new(0.3 + 0.7 * out)
				if own then
					line(w, l.own, where[l.a], where[l.b], 0.12 + 0.69 * high)
					l.ownGlow.Attachment0.Position, l.ownGlow.Attachment1.Position = where[l.a], where[l.b]
					l.ownGlow.Width0, l.ownGlow.Width1 = 1.2 + 6.3 * high, 1.2 + 6.3 * high
				else
					put(l.own, space * AWAY)
				end
			end
			S.trail.Enabled = own and high > 0.04 and not w.Calm
			if own then
				local heart, wide = where[1], 1
				for _, p in where do
					wide = math.max(wide, (p - heart).Magnitude)
				end
				S.trail.Parent.CFrame, S.trail.Parent.Size = space * CF(heart), V(1.7 * wide, wide, 1)
			end
		end
		settle()

		S.key.Parent.CFrame = me.Feet * (if close then CF(-6, 7, -7) elseif T < K.touch then CF(4, 7, 9) else CF(4, 8, -10))
		S.key.Brightness = if close then 1.2 else 0.9
		S.gold.Parent.Position, S.gold.Brightness = at + (workspace.CurrentCamera.CFrame.Position - at).Unit * 1.4 * size + V(0, 0.4, 0), if T < K.answer then 1.1 else 0.8
	end,
	Clean = function(w)
		w.Set.trail.Enabled, w.Set.tail.Enabled = false, false
	end,
})
