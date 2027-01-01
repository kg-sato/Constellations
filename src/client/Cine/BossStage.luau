--!nocheck
-- Cine/BossStage (31 December 2026): what the entrances of all bosses have in common, as Cine/WingStage has it for the films about new wings. Seven slow, low pictures:
--   1 sign    its sign alone in its weather, he at its foot         2 wake    close under it: its light wakes
--   3 omen    the light goes out of it, a first piece of the creature      4 near    a piece of it close to the lens, an eye glows       5 rise    it comes up
--   6 stroke  a stroke hits its crown, its eyes light up, it roars, and its mouth comes over the lens       7 home    it stands in its home, he small before it, the words over it
-- 1, 2, 6 and 7 are the stage's: the sign's light, sky and sun, stroke, eyes, roar, swallowing, words, sound, he, skip, clean-up. 3, 4 and 5, how it
-- comes and what its place does, belong to Cine/BossWays/<Id>, which returns BossStage.New(d). docs/BOSS_FILMS.md says what d hands over and how a boss is made.
-- It is never seen whole before 5. A click goes to the last picture. Set space: the ground is y 0, the sign stands at 0, the lens looks toward -Z; its home lies
-- HIGH studs over that, a place for picture 4 at INSIDE.
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Config = ReplicatedStorage:WaitForChild("Config")
local EventsConfig = require(Config:WaitForChild("EventsConfig"))
local PetsConfig = require(Config:WaitForChild("PetsConfig"))
local LuckMath = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("LuckMath"))
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))
local Client = script.Parent.Parent
local BodyPose = require(Client:WaitForChild("Flight"):WaitForChild("BodyPose"))
local FXKit = require(Client:WaitForChild("Flight"):WaitForChild("FXKit"))
local Shine = require(Client:WaitForChild("Flight"):WaitForChild("Shine"))
local ScreenKit = require(Client:WaitForChild("UI"):WaitForChild("ScreenKit"))
local PetVisual = require(Client:WaitForChild("PetVisualController"))
local Sets = require(script.Parent:WaitForChild("Sets"))

local BossStage = {}
local TX = FXKit.T
local V, CF, ANG, RGB, rad, PI = Vector3.new, CFrame.new, CFrame.Angles, Color3.fromRGB, math.rad, math.pi
local smooth, span = Sets.Smooth, Sets.Span
local UP, WHITE = Vector3.yAxis, Color3.new(1, 1, 1)
local HIGH, INSIDE = V(0, 500, 0), V(0, 1100, 0)
BossStage.HIGH, BossStage.INSIDE = HIGH, INSIDE
-- strips for streams (tools/art/vfx_boss.py): fine lines of light, the same with few broad ones for what is far, water or snow torn upward
BossStage.STRANDS, BossStage.FAR, BossStage.SPRAY = FXKit.tex("vfx_strands") or "rbxassetid://118807239361255", FXKit.tex("vfx_strands_far") or "rbxassetid://78204377889696", FXKit.tex("vfx_spray") or "rbxassetid://70562744252954"

-- the seconds at which the pictures begin (sign is the second one's: the first begins at 0) and what happens in them
local TIMES = { wake = 2.9, sign = 2.6, call = 3.62, light = 4.1, near = 6.4, rise = 7.8, strike = 8.95, bolt = 9.15, roar = 9.65, gulp = 10.35, home = 11.1, word = 11.62, still = 12.5, End = 14.4 }
local UNDER = 0.285 -- at home the words fill the picture down to a quarter, its crown begins here
local FACES = { "Bk", "Dn", "Ft", "Lf", "Rt", "Up" }

do -- his poses, in degrees
	local function D(x, y, z)
		return V(rad(x), rad(y or 0), rad(z or 0))
	end
	local P = BodyPose.POSES
	P.bossSmall = { Waist = D(10), Neck = D(26), LArm = D(6, 0, -20), RArm = D(6, 0, 20), LElbow = D(16), RElbow = D(16), LLeg = D(4, 0, -7), RLeg = D(-6, 0, 7), LKnee = D(-6), RKnee = D(-8) }
	P.bossWind = { RootDrop = V(0.25), Root = D(-12), Waist = D(-20), Neck = D(10), LArm = D(96, 0, 24), RArm = D(112, 0, -20), LElbow = D(78), RElbow = D(70), LLeg = D(52, 0, -10), RLeg = D(-26, 0, 12), LKnee = D(-56), RKnee = D(-24) }
	P.bossAwe = { RootDrop = V(0.08), Waist = D(16), Neck = D(24), LArm = D(36, 0, -46), RArm = D(30, 0, 48), LElbow = D(30), RElbow = D(34), LLeg = D(20, 0, -10), RLeg = D(-22, 0, 10), LKnee = D(-20), RKnee = D(-14) }
end

------------------------------------------------------------------------------------------------------------ small helpers, for the ways too

function BossStage.Grey(k)
	return Color3.new(k, k, k)
end
local grey = BossStage.Grey

-- a direction: degrees to the right of -Z, over the horizon
function BossStage.Toward(az, el)
	az, el = rad(az), rad(el)
	return V(math.sin(az) * math.cos(el), math.sin(el), -math.cos(az) * math.cos(el))
end
local toward = BossStage.Toward

-- something struck at 0 comes to rest
function BossStage.Swing(t, speed, dies)
	return if t < 0 then 0 else math.sin(t * speed) * math.exp(-dies * t)
end

-- a joint's turn in the degrees of the creature files (x = forward, y = over to its side, z = round): the numbers of tools/art/beasts_boss/_shot.py pose=
function BossStage.Turn(q)
	return ANG(rad(-q[1]), rad(q[3] or 0), rad(q[2] or 0))
end

local parts, places = {}, {}
local function put(p, cf)
	table.insert(parts, p)
	table.insert(places, cf)
end
BossStage.Put = put -- a part to its place at the end of this frame, all of them in one go

-- a Beam in set space. o: Tex, Tile, Speed, W0, W1, Segments, Glow, Z, Color, Fade ({ time, see-through ... }). r.x = the Beam, off until it is switched on;
-- r.At(p0, p1, p2, p3) = along that bow
function BossStage.Stream(w, o)
	local a, b, x = Instance.new("Attachment"), Instance.new("Attachment"), Instance.new("Beam")
	local hold = w.Hold
	a.Parent, b.Parent = hold, hold
	x.Attachment0, x.Attachment1, x.Texture = a, b, o.Tex
	x.TextureMode, x.TextureLength, x.TextureSpeed, x.Segments = Enum.TextureMode.Wrap, o.Tile or 60, o.Speed or 1, o.Segments or 20
	x.LightEmission, x.LightInfluence, x.FaceCamera, x.ZOffset = o.Glow or 0.5, 0, true, o.Z or 0
	x.Width0, x.Width1, x.Enabled = o.W0, o.W1 or o.W0, false
	if o.Color then
		x.Color = if typeof(o.Color) == "Color3" then ColorSequence.new(o.Color) else o.Color
	end
	x.Transparency = FXKit.seqT(o.Fade or { 0, 1, 0.12, o.Alpha or 0.3, 0.8, o.Alpha or 0.3, 1, 1 })
	x.Parent = hold
	local r = { x = x }
	local function lay(at, p, d)
		at.CFrame = CFrame.lookAlong(p, d, if math.abs(d.Unit.Y) > 0.98 then Vector3.xAxis else UP) * ANG(0, PI / 2, 0) -- (a Beam leaves along an attachment's X)
	end
	function r.At(p0, p1, p2, p3)
		local d0, d1 = p1 - p0, p3 - p2
		if d0.Magnitude < 0.01 or d1.Magnitude < 0.01 then
			return
		end
		lay(a, p0, d0)
		lay(b, p3, d1)
		x.CurveSize0, x.CurveSize1 = d0.Magnitude, d1.Magnitude
	end
	return r
end

-- the first `u` of a bow (de Casteljau): a stream that grows
function BossStage.First(u, a, b, c, d)
	local ab, bc, cd = a:Lerp(b, u), b:Lerp(c, u), c:Lerp(d, u)
	local abc, bcd = ab:Lerp(bc, u), bc:Lerp(cd, u)
	return a, ab, abc, abc:Lerp(bcd, u)
end

-- n streams of water or snow that can be thrown up: throw(first, count, at, wide, high, on)
function BossStage.Spray(w, n, c0, c1)
	local list = {}
	for i = 1, n do
		list[i] = BossStage.Stream(w, { Tex = BossStage.SPRAY, Tile = 52, Speed = 1.5 + 0.3 * (i % 3), W0 = 20, W1 = 34, Segments = 6, Glow = 0.3, Color = ColorSequence.new(c0, c1), Fade = { 0, 0.05, 0.4, 0.15, 0.75, 0.55, 1, 1 }, Z = 1 })
	end
	return function(k, count, at, wide, h, on)
		for i = 0, count - 1 do
			local q = list[k + i]
			q.x.Enabled = on and h > 1
			if q.x.Enabled then
				local a = 2 * PI * i / count
				local p = at + V(wide * math.cos(a), -4, 0.7 * wide * math.sin(a))
				local top = h * (0.72 + 0.28 * math.sin(2.4 * i + 1))
				q.x.Width0, q.x.Width1 = 0.75 * h ^ 0.5 * 2.6 + 0.3 * wide, 0.75 * h ^ 0.5 * 4.6 + 0.4 * wide
				local out = V(0.34 * wide * math.cos(a), 0, 0.3 * wide * math.sin(a))
				q.At(p, p + UP * top * 0.4, p + out * 0.6 + UP * top * 0.7, p + out + UP * top)
			end
		end
	end
end

-- the engine's own water in the box (set space), with its glints; again with on = false takes it away and gives the engine its colours back. Its triangles go with
-- its area: 500 x 480 studs cost about 40,000
function BossStage.Sea(w, on, at, size, color, waves)
	local T = workspace.Terrain
	if not T then
		return
	end
	T:FillBlock(w.Space * CF(at), size, if on then Enum.Material.Water else Enum.Material.Air)
	if on then
		w.water = { WaterColor = T.WaterColor, WaterReflectance = T.WaterReflectance, WaterTransparency = T.WaterTransparency, WaterWaveSize = T.WaterWaveSize, WaterWaveSpeed = T.WaterWaveSpeed }
		T.WaterColor, T.WaterReflectance, T.WaterTransparency, T.WaterWaveSize, T.WaterWaveSpeed = color, 0.7, 0, waves or 0.62, 16
	else
		for k, v in w.water or {} do
			T[k] = v
		end
	end
end

------------------------------------------------------------------------------------------------------------ the air
-- What lies between the lens and the creature (31 December 2026; owner: "more / higher quality vfx, in terms of for example the tiktok video had, where it made it more cinematic"):
-- few, large, soft pictures (tools/art/vfx_boss.py), all slow, each one call. All places in set space. Phones get fewer of them. The stage uses them in its own pictures, a way
-- takes what it needs for its place. What plays at a time (T, t0) is worked out from it.
--   Mist(w, o)      a torn bank of cloud from one point to another     .At(from, to, rise) .Show(0..1)       o: High, Color, Speed, Tile, Glow, Tex (vfx_fog: softer, for what is near)
--   Shafts(w, o)    light that falls in soft rays                      .At(from, to) .Show(0..1)             o: W0, W1, Color
--   Near(w, o)      close before the lens: long streaks, a few flakes or drops out of focus      call it with true / false once a frame      o: Wind, Color, Streaks, Blobs
--   Strike(w, o)    a stroke of lightning: three quick blows, branches that thin out             .Play(T, t0, from, to) -> how bright it is now     o: Color, Wide, First (vfx_strike_b)
--   Arcs(w, n, o)   sparks that jump about on a crown or a sign                                  .Play(T, points, size, 0..1, lens, how often 0..1)     o: Color
--   Splash(w, n, o) a wall of water or snow, thrown up                                           .Play(T, t0, at, wide, high)                o: Color
--   Foam(w, o)      foam or blown snow that spreads flat on the ground                           .Play(T, t0, at, r0, r1, seconds)           o: Color
--   Rings(w, o)     thick soft rings of pushed air, and mist that is blown at the lens           .Play(T, t0, at, lens)                      o: Color
--   Drips(w, n, o)  what runs off it as it rises                       .At(points, on)                       o: Color
--   Floaters(w, o)  its home: things of three sizes that hang in the air                         .On(true / false)                           o: Tex, Color, Rise
--   Caustics(w, list, color)   nets of light on a floor                                          { { at, size } ... } -> .Show(true / false)
local function picture(name)
	return FXKit.tex(name) or ""
end

local function dice(a, b) -- 0..1, always the same for the same two numbers
	return (math.sin(a * 127.1 + b * 311.7) * 43758.5453) % 1
end

-- a picture that turns to the lens: c(at, wide, high, shows, cell, turn); cell = which quarter of a sheet
local function card(w, name, o)
	local a, g, im = Instance.new("Attachment"), Instance.new("BillboardGui"), Instance.new("ImageLabel")
	a.Parent = w.Hold
	g.Name, g.LightInfluence, g.Brightness, g.Size, g.Enabled, g.Adornee, g.Parent = name, 0, o.Bright or 1, UDim2.fromScale(10, 10), false, a, a
	im.BackgroundTransparency, im.Image, im.ImageColor3, im.Size, im.Parent = 1, picture(name), o.Color or WHITE, UDim2.fromScale(1, 1), g
	if o.Cell then
		im.ImageRectSize = Vector2.new(o.Cell, o.Cell)
	end
	return function(at, wide, high, shows, cell, turn)
		g.Enabled = shows > 0.01
		if g.Enabled then
			a.Position, g.Size, im.ImageTransparency, im.Rotation = at, UDim2.fromScale(wide, high), 1 - math.min(shows, 1), turn or 0
			if cell then
				im.ImageRectOffset = Vector2.new(cell % 2 * o.Cell, cell // 2 % 2 * o.Cell)
			end
		end
	end
end

-- a Beam that shows k of itself, in twentieths: nothing is written while that does not change
local function shows(r, points)
	local now = -1
	return function(k)
		k = math.floor(math.clamp(k, 0, 1) * 20 + 0.5) / 20
		if k ~= now then
			now = k
			r.x.Enabled = k > 0
			local t = {}
			for i = 1, #points, 2 do
				t[i], t[i + 1] = points[i], 1 - k * points[i + 1]
			end
			r.x.Transparency = FXKit.seqT(t)
		end
	end
end

function BossStage.Mist(w, o)
	local tex = FXKit.tex(o.Tex or "vfx_mist") or picture("vfx_mist") -- (a Beam without a picture is a solid sheet)
	local r = BossStage.Stream(w, { Tex = tex, Tile = o.Tile or 340, Speed = o.Speed or 0.05, W0 = o.High, Segments = 8, Glow = o.Glow or 0.12, Color = o.Color })
	return { x = r.x, Show = shows(r, { 0, 0, 0.22, 1, 0.78, 1, 1, 0 }), At = function(from, to, rise)
		local d, up = (to - from) / 3, UP * (rise or 0)
		r.At(from, from + d + up, to - d + up, to)
	end }
end

function BossStage.Shafts(w, o)
	local r = BossStage.Stream(w, { Tex = picture("vfx_shafts"), W0 = o.W0 or 24, W1 = o.W1 or 120, Segments = 10, Glow = 0.8, Color = o.Color }) -- (a Beam reads its fade only at its segments: with one of them it would not be there)
	r.x.TextureMode, r.x.TextureLength, r.x.TextureSpeed = Enum.TextureMode.Stretch, 1, 0
	return { x = r.x, Show = shows(r, { 0, 0, 0.14, 1, 0.7, 0.7, 1, 0 }), At = function(from, to)
		local d = (to - from) / 3
		r.At(from, from + d, to - d, to)
	end }
end

function BossStage.Near(w, o)
	local wind = o.Wind or V(40, -14, 0)
	local blobs = w.Emitter(CF(), V(15, 9, 3), { tex = picture("vfx_blur_fb"), book = "pick", grid = 2, rate = o.Blobs or 5, life = NumberRange.new(1, 1.8), size = FXKit.seq({ 0.35, 0.6, 0.7 }, 0.3), alpha = FXKit.fade(0.68, 0.3, 0.6),
		speed = NumberRange.new(0.2, 0.8), accel = wind * 0.09, light = 0.4, color = ColorSequence.new(o.Color or WHITE) })
	local streaks = w.Emitter(CF(), V(60, 34, 24), { tex = TX.line or TX.streak, rate = o.Streaks or 40, life = NumberRange.new(0.35, 0.6), size = FXKit.seq({ 3, 5.5 }, 1.2), alpha = FXKit.fade(0.5, 0.12, 0.6), speed = NumberRange.new(1, 3), accel = wind * 4,
		orient = Enum.ParticleOrientation.VelocityParallel, light = 0.4, color = ColorSequence.new(o.Color or WHITE) })
	return function(on)
		on = on
		blobs.Enabled, streaks.Enabled = on, on
		if on then
			local c = workspace.CurrentCamera.CFrame
			blobs.Parent.CFrame, streaks.Parent.CFrame = c * CF(0, 0, -8), c * CF(0, 0, -34)
		end
	end
end

local BLOWS = { { 0, 1 }, { 0.05, 0.3 }, { 0.09, 1 }, { 0.16, 0.25 }, { 0.2, 0.9 }, { 0.3, 0.45 }, { 0.52, 0 } } -- seconds after it began, how bright: twice on the same way, the third time on another
function BossStage.Strike(w, o)
	local list = {}
	for i, name in { o.First or "vfx_strike_a", "vfx_strike_c" } do
		local x = BossStage.Stream(w, { Tex = picture(name), W0 = 1, Segments = 1, Glow = 1, Color = o.Color })
		x.x.TextureMode, x.x.TextureLength, x.x.TextureSpeed, x.x.Transparency = Enum.TextureMode.Stretch, 1, 0, NumberSequence.new(0)
		list[i] = x
	end
	return { Play = function(T, t0, from, to)
		local t, k = T - t0, 0
		for i = 1, #BLOWS - 1 do
			local a, b = BLOWS[i], BLOWS[i + 1]
			if t >= a[1] and t < b[1] then
				k = a[2] + (b[2] - a[2]) * (t - a[1]) / (b[1] - a[1])
			end
		end
		for i, r in list do
			r.x.Enabled = k > 0.02 and i == (if t < 0.18 then 1 else 2)
			if r.x.Enabled then
				local d = (to - from) / 3
				r.At(from, from + d, to - d, to)
				r.x.Width0 = 1.25 * d.Magnitude * (o.Wide or 1) * (0.9 + 0.1 * k) -- (the picture is half as wide as it is long)
				r.x.Width1, r.x.Brightness = r.x.Width0, 0.3 + 1.2 * k
			end
		end
		return k
	end }
end

function BossStage.Arcs(w, n, o)
	local list = {}
	for i = 1, n do
		list[i] = card(w, "vfx_arcs", { Cell = 512, Color = o.Color, Bright = 2.2 })
	end
	return { Play = function(T, points, size, k, lens, often)
		for i, c in list do
			local slot = math.floor(8 * T + 0.37 * i)
			local on = k > 0 and dice(slot, i) < (often or 0.62)
			local at, s = points[1 + math.floor(dice(slot, i + 7) * #points)], size * (0.7 + 0.6 * dice(slot, i + 3))
			c(at + UP * 0.14 * s + (lens - at).Unit * 5, s, s, if on then k else 0, math.floor(4 * dice(slot, i + 5)), 50 * dice(slot, i + 9) - 25)
		end
	end }
end

function BossStage.Splash(w, n, o)
	local list = {}
	for i = 1, n do
		list[i] = card(w, "vfx_plume_fb", { Cell = 512, Color = o.Color, Bright = 1.1 })
	end
	local ropes = {} -- a high one falls back in ropes: sheets of strands that bow over to all sides
	for i = 1, math.ceil(0.6 * n) do
		local x = BossStage.Stream(w, { Tex = if i % 3 == 0 then BossStage.SPRAY else BossStage.STRANDS, Tile = 90, Speed = 1.5 + 0.3 * (i % 3), W0 = 1, Segments = 16, Glow = 0.4, Color = o.Color })
		ropes[i] = { x = x.x, At = x.At, Show = shows(x, { 0, 0.9, 0.5, 0.85, 0.85, 0.5, 1, 0 }) }
	end
	local function rope(i) -- none that comes at the lens: it would stand before it like a sheet
		local a = 2 * PI * (i + 0.5) / #ropes
		return if math.abs(math.cos(a)) > 0.6 then 1 elseif math.sin(a) > 0 then 0 else 0.45
	end
	return { Play = function(T, t0, at, wide, high)
		for i, q in ropes do
			local u = (T - t0 - 0.04 * i) / 1.5
			local on = high >= 60 and u > 0 and u < 1
			q.Show(if on then math.min(u / 0.1, 1) * (1 - u) ^ 0.7 * rope(i) else 0)
			if on then
				local a = 2 * PI * (i + 0.5) / #ropes
				local out, h = V(math.cos(a), 0, 0.6 * math.sin(a)), high * (0.62 + 0.3 * dice(i, 5)) * (if math.sin(a) > 0.2 then 0.55 else 1)
				local p0 = at + out * wide * 0.55
				local p3 = at + out * (wide + (0.45 + 0.3 * dice(i, 6)) * high)
				q.At(BossStage.First(math.clamp(u / 0.4, 0.05, 1), p0, p0 + UP * h * 1.35 + out * 0.1 * high, p3 + UP * h * 0.95, p3))
				q.x.Width0, q.x.Width1 = 0.2 * high, 0.34 * high
			end
		end
		for i, c in list do
			local a, r = 2 * PI * i / n, dice(i, 3)
			local u = (T - t0 - 0.05 * (i % 4)) / (1 + 0.5 * r)
			if u <= 0 or u >= 1 then
				c(at, 1, 1, 0)
				continue
			end
			local h = high * (0.6 + 0.4 * r) * (if math.sin(a) > 0.2 then 0.5 else 1) -- (low before it, so that it is never hidden)
				* (0.3 + 0.8 * (1 - (1 - u) ^ 2.6))
			local p = at + V(wide * math.cos(a), 0, 0.7 * wide * math.sin(a)) * (1 + 0.25 * u)
			c(p + UP * (0.4 * h - 0.5 * high * math.max(u - 0.45, 0) ^ 2), 1.25 * h, h, math.min(u / 0.07, 1) * (1 - u) ^ 1.2 * (if math.abs(math.cos(a)) < 0.6 then 0.4 else 0.95), i) -- (thin before and behind it: it has to be seen)
		end
	end }
end

function BossStage.Foam(w, o)
	local p, dec = Instance.new("Part"), Instance.new("Decal")
	p.Name, p.Transparency, p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = "Foam", 1, true, false, false, false, false
	dec.Face, dec.Texture, dec.Color3, dec.Transparency, dec.Parent = Enum.NormalId.Top, picture("vfx_foam"), o.Color or WHITE, 1, p
	p.Parent = w.Hold.Parent
	return { Play = function(T, t0, at, r0, r1, seconds)
		local u = (T - t0) / seconds
		local on = u > 0 and u < 1
		dec.Transparency = if on then 1 - math.min(u / 0.12, 1) * (1 - u) ^ 0.8 * (o.Alpha or 0.8) else 1
		if on then
			local r = r0 + (r1 - r0) * (1 - (1 - u) ^ 2)
			p.Size, p.CFrame = V(2 * r, 0.1, 2 * r), w.Space * CF(at) * ANG(0, 0.25 * u + r1, 0)
		end
	end }
end

function BossStage.Rings(w, o)
	local rings, blown = {}, {}
	for i = 1, 4 do
		rings[i] = card(w, "vfx_airring", { Color = o.Color, Bright = 1.2 })
	end
	for i = 1, if FXKit.DeviceScale < 1 then 3 else 5 do
		blown[i] = card(w, "vfx_plume_fb", { Cell = 512, Color = o.Color })
	end
	return { Play = function(T, t0, at, lens)
		for i, c in rings do
			local u = (T - t0 - 0.15 * (i - 1)) / 0.85
			local s = 12 + 250 * math.clamp(u, 0, 1) ^ 0.75
			c(at, s, s, if u > 0 and u < 1 then 0.8 * math.min(u / 0.1, 1) * (1 - u) ^ 1.1 else 0, nil, 70 * i + 40 * u)
		end
		for i, c in blown do -- out of its mouth, past us
			local u = (T - t0 - 0.1 * i) / 0.6
			local side = V(math.cos(2.4 * i), math.sin(2.4 * i) - 0.3, 0) * 26
			local s = 16 + 70 * math.clamp(u, 0, 1)
			c(at:Lerp(lens, 0.86 * math.clamp(u, 0, 1) ^ 1.4) + side * math.clamp(u, 0, 1), s, s, if u > 0 and u < 1 then 0.6 * math.min(u / 0.2, 1) * (1 - u) else 0, i, 137 * i)
		end
	end }
end

function BossStage.Drips(w, n, o)
	local list = {}
	for i = 1, n do
		list[i] = w.Emitter(CF(), V(12, 3, 8), { tex = TX.line or TX.streak, rate = 40, life = NumberRange.new(0.7, 1.2), size = FXKit.seq({ 1.4, 3.4 }, 0.8), alpha = FXKit.fade(0.2, 0.06, 0.4), speed = NumberRange.new(0.5, 2), accel = V(0, -90, 0),
			orient = Enum.ParticleOrientation.VelocityParallel, light = 0.45, color = ColorSequence.new(o.Color or WHITE) })
	end
	return { At = function(points, on)
		for i, e in list do
			e.Enabled = on and points[i] ~= nil
			if e.Enabled then
				e.Parent.Position = points[i]
			end
		end
	end }
end

function BossStage.Floaters(w, o)
	local rise, tex, color = o.Rise or 1.4, o.Tex or TX.glow, ColorSequence.new(o.Color or WHITE)
	local list = {}
	for i, q in { { 30, 0.8, 0.15 }, { 9, 3, 0.25 } } do -- how many a second, how large, how see-through
		list[i] = w.Emitter(CF(HIGH + V(0, 40, 40)), V(170, 90, 130), { tex = tex, rate = q[1], life = NumberRange.new(3, 5), size = FXKit.seq({ 0.7 * q[2], q[2], q[2] }, 0.4 * q[2]), alpha = FXKit.fade(q[3], 0.2, 0.7), speed = NumberRange.new(0.3, 1.2), accel = V(0.3, rise, 0), light = 0.6, color = color })
	end
	local near = w.Emitter(CF(), V(15, 8, 3), { tex = if o.Tex then o.Tex else picture("vfx_blur_fb"), book = if o.Tex then nil else "pick", grid = if o.Tex then nil else 2, rate = 2.6, life = NumberRange.new(2.4, 3.6), size = FXKit.seq({ 0.7, 0.95, 1 }, 0.45), alpha = FXKit.fade(0.5, 0.3, 0.6),
		speed = NumberRange.new(0.1, 0.3), accel = V(0.05, 0.12 * rise, 0), light = 0.6, color = color })
	table.insert(list, near)
	return { On = function(on)
		for _, e in list do
			e.Enabled = on
		end
		if on then
			near.Parent.CFrame = workspace.CurrentCamera.CFrame * CF(0, 0, -9)
		end
	end }
end

function BossStage.Caustics(w, list, color)
	local all = {}
	for i, q in list do
		for k = 1, 2 do -- two nets that slide over each other
			local b = w.Flow({ From = q[1] + V(-q[2], 0.1 * k, 0), To = q[1] + V(q[2], 0.1 * k, 0), Side = Vector3.zAxis, W0 = 2 * q[2], Tex = TX.caustic, Tile = 70 + 34 * k, Speed = if k == 1 then 0.05 else -0.04, Alpha = 0.55, Fade = 0.55 })
			b.Color, b.Enabled = ColorSequence.new(color), false
			b.Transparency = FXKit.seqT({ 0, 1, 0.3, 0.5, 0.7, 0.5, 1, 1 })
			table.insert(all, b)
		end
	end
	return { Show = function(on)
		for _, b in all do
			b.Enabled = on
		end
	end }
end

------------------------------------------------------------------------------------------------------------ a puppet
-- A model of tools/art/boss_kit.py (body, folding): its parts' names say which hinge they turn on, grains say where the hinges are and what hangs on what, so any set of
-- joints will do: three heads, six wings, the fingers of a fist. It looks toward -Z in its model (a sign toward +Z).
--   b.Stand(root, turns, k)      all of it: root = where its foot is (world), turns = { Joint = CFrame }, k = how large
--   b.Hang(joint, frame, k)      one joint alone, its hinge at `frame` (world): for a body that is not one piece just now
--   b.Show(joint, on), b.Only(joints)   one joint or all of it: what is to be seen: true = all, false = nothing, or { Joint = true ... }
--   b.Mark(name)                 a place on it, world: Mouth, Crown, EyeL, Tip1 ...       b.Has(name)
--   b.Fold(u)                    turns for Stand: how it folds, 0 = as it was built, 1 = open (a table of its own each time); b.Fold({ Index0 = 0.4 ... }) = each joint by itself
--   b.Light(eyes, crown, rest)   how bright its lights burn, 0 to 1
--   b.at, b.up, b.order          the hinges in the model, what each hangs on, all joints from the root outward; b.frame = where each hinge was put this frame
function BossStage.Puppet(w, name)
	local m = w.Prop(name, CF())
	local b = { at = {}, up = {}, list = {}, order = {}, frame = {}, mark = {}, axis = {}, eyes = {}, crown = {}, rest = {}, body = {}, k = 1 }
	local solid = {}
	for _, p in Sets.Parts(m) do
		local bits = p.Name:sub(#name + 2):split("__")
		local at = w.Space:PointToObjectSpace(p.Position)
		if bits[1] == "At" then
			b.at[bits[2]], b.up[bits[2]], b.list[bits[2]] = at, if bits[3] ~= "" then bits[3] else nil, {}
		elseif bits[1] == "Mk" then
			b.mark[bits[3]] = { bits[2], at }
		elseif bits[1] == "Ax" then
			b.axis[bits[2]] = { at, rad(tonumber(bits[3]) or 0) }
		else
			table.insert(solid, { p, bits[1], bits[2] })
			continue
		end
		p.Parent = nil
	end
	b.mark.Crown = b.mark.Crown or b.mark.Halo or b.mark.Head -- (not every creature has a crown or a mouth of its own)
	b.mark.Mouth = b.mark.Mouth or b.mark.Head
	for j, a in b.axis do
		a[1] = (a[1] - b.at[j]).Unit
	end
	table.sort(solid, function(x, y) -- (the game hands them out in any order: the same hair in every film)
		return x[1].Name < y[1].Name
	end)
	local nth, joints = {}, 0
	for _, q in solid do
		local p, kind, joint = q[1], q[2], q[3]
		if not nth[joint] then
			nth[joint], joints = joints, joints + 1
		end
		local n = nth[joint] -- what hangs on one joint lies a hair off what hangs on the next: turned against each other their faces often met in one plane
		local rel = CF(0.04 * (n * 3 % 7 - 3), 0.04 * (n * 5 % 7 - 3), 0.04 * (n * 6 % 7 - 3)) * CF(-b.at[joint]) * w.Space:ToObjectSpace(p.CFrame)
		table.insert(b.list[joint], p)
		local grow = if joint == "Jaw" then 0.978 else 1 + 0.003 * (n % 4) + (if kind == "GlowEyes" or kind == "Crown" then 0.003 else 0)
		p.Size *= grow
		b.list[joint][p] = { pos = rel.Position * grow, rot = rel.Rotation, size = p.Size, k = 1 }
		if kind ~= "P" then
			table.insert(if kind == "GlowEyes" then b.eyes elseif kind == "GlowCrown" then b.crown else b.rest, p)
		else
			table.insert(b.body, p)
		end
	end
	local function deep(j)
		return if b.up[j] then deep(b.up[j]) + 1 else 0
	end
	for j in b.at do
		table.insert(b.order, j)
	end
	table.sort(b.order, function(x, y)
		local dx, dy = deep(x), deep(y)
		return if dx == dy then x < y else dx < dy
	end)
	function b.Hang(joint, frame, k)
		b.frame[joint], b.k = frame, k or 1
		for _, p in ipairs(b.list[joint]) do
			local e = b.list[joint][p]
			if e.k ~= b.k then
				e.k, p.Size = b.k, e.size * b.k
			end
			put(p, frame * (e.rot + e.pos * b.k))
		end
	end
	function b.Stand(root, turns, k)
		k = k or 1
		for _, j in b.order do
			local up = b.up[j]
			local at = if up then b.frame[up] * CF((b.at[j] - b.at[up]) * k) else root * CF(b.at[j] * k)
			b.Hang(j, if turns and turns[j] then at * turns[j] else at, k)
		end
	end
	function b.Only(joints)
		for j, list in b.list do
			w.Show(list, joints == true or joints ~= false and joints[j] == true)
		end
	end
	function b.Show(joint, on)
		w.Show(b.list[joint], on)
	end
	function b.Has(mark)
		return b.mark[mark] ~= nil
	end
	function b.Mark(mark)
		local q = b.mark[mark]
		return b.frame[q[1]] * ((q[2] - b.at[q[1]]) * b.k)
	end
	function b.Fold(u)
		local t = {}
		for j, a in b.axis do
			t[j] = CFrame.fromAxisAngle(a[1], a[2] * (if type(u) == "table" then u[j] or 0 else u))
		end
		return t
	end
	function b.Light(eyes, crown, rest)
		Sets.Paint(b.eyes, grey(0.05 + 0.95 * eyes))
		Sets.Paint(b.crown, grey(crown))
		Sets.Paint(b.rest, grey(rest))
	end
	return b
end

------------------------------------------------------------------------------------------------------------ a film

function BossStage.New(d)
	local X = { Slot = "Boss", Once = true }
	local Id = d.Id
	local K = table.clone(TIMES)
	for name, at in d.Times or {} do -- its own seconds; one of the stage's may move by half a second
		assert(not TIMES[name] or math.abs(at - TIMES[name]) <= 0.5, Id .. ": " .. name .. " is more than half a second away from the stage's")
		K[name] = at
	end
	local H = d.Home -- how it is seen at home if the way does not say it: low at its foot, its crown right under the words
	H.Cam = H.Cam or { V(6, 2, 104), V(0, 2.4, 116) }
	H.Look = H.Look or { V(0, 80, 4), V(0, 90, 4) }
	-- the storm is nearly without colour until the stroke, so that the light of the sign and of the creature is the only strong one; then it has all of its colour
	local function dull(c, k)
		local l = 0.3 * c.R + 0.59 * c.G + 0.11 * c.B
		return c:Lerp(Color3.new(0.93 * l, 0.99 * l, math.min(1.12 * l, 1)), k)
	end
	local colours, greys = {}, table.clone(d.Storm)
	for name, c in d.Storm do
		if typeof(c) == "Color3" then
			colours[name], greys[name] = c, dull(c, 0.62)
		end
	end
	local gentle = d.Gentle == true -- the calm one: no strokes, no roar, no swallowing. At bolt its light wakes, at roar it lowers its head to us, and warm light fills the picture
	local burn = d.Burn or 1 -- how bright its light burns: neon goes toward white, violet is violet at about 0.6
	local dim = d.Dim or { 0.4, 0.62 } -- its crown and the rest of its light before the stroke wakes them
	local head, rimOn = d.Head or "Head", d.Rim or d.Head or "Head"

	function X.Build(w)
		local few = FXKit.DeviceScale < 1
		-- S.out: seen in 1, 2, 3, 5 and 6; S.place: only in 1 to 3, the sign belongs to it; S.home: in 7. A way puts its models into these or shows them itself
		local S = { out = {}, place = {}, home = {}, few = few }
		local A = {} -- the air is the stage's own: a way's names in S cannot run into it
		w.air = A
		w.Set, w.K, w.Hold = S, K, w.Light(0).Parent -- (everything that streams hangs on Hold: set space is its own)
		w.Hold.Name, w.Hold.CFrame = "Streams", w.Space
		-- the sign and its light
		S.sign = if d.Folding then BossStage.Puppet(w, Id .. "Sign") else w.Prop(Id .. "Sign", CF(d.Sign.At))
		if not d.Folding then
			table.insert(S.place, S.sign)
			S.signLit, S.signIce = Sets.Parts(S.sign, "Glow"), {}
			for _, p in Sets.Parts(S.sign) do
				if not p.Name:find("Glow", 1, true) then
					p.Color = d.Sign.Tint or WHITE
				end
			end
		end
		S.spark = w.Light(70)
		S.spark.Color, S.spark.Parent.CFrame = d.Light, w.Space * CF(d.Sign.Fire + V(0, 0, 14))
		local behind = w.Light(0).Parent
		behind.CFrame = w.Space * CF(d.Sign.Fire + (d.Sign.Behind or V(0, 20, -62)))
		S.aura, S.core = Shine.Halo(behind, { Color = d.Light, Size = 60, Alpha = 0.85 }), Shine.Halo(S.spark.Parent, { Color = d.Light, Size = 18, Alpha = 0.6 })
		A.sparks = BossStage.Arcs(w, if few then 3 else 5, { Color = d.Pale })
		-- the air: a bank of cloud behind what we look at, one before it, one close by; light that falls through them; what flies past the lens
		A.banks = {}
		for i, speed in { 0.03, 0.05, -0.045, 0.09 } do -- behind it, before its foot, across it, close before the lens
			A.banks[i] = BossStage.Mist(w, { High = 60, Color = dull(d.Mist, 0.75):Lerp(RGB(52, 60, 84), if i == 1 then 0.1 else 0.3), Speed = speed, Glow = 0.1, Tex = if i > 2 then "vfx_fog" else nil })
		end
		A.shafts = {}
		for i = 1, if few then 2 else 3 do
			A.shafts[i] = BossStage.Shafts(w, { Color = d.ShaftColor or RGB(196, 214, 255) })
		end
		A.near = BossStage.Near(w, { Wind = d.Wind, Color = d.Pale })
		A.flashAt = w.Light(0).Parent
		A.flash = Shine.Halo(A.flashAt, { Color = d.Pale, Size = 300, Alpha = 0.5 })
		A.floaters = BossStage.Floaters(w, d.Floaters or {})
		S.mist = w.Band({ At = V(0, 26, -60), R = 760, H = 190, Tex = Sets.CLOUDS, Speed = d.MistSpeed or 26 })
		-- the creature; the stroke: one bolt into its crown, two thinner ones into other points of it
		w.boss = BossStage.Puppet(w, Id .. "Body")
		A.strikes = {}
		for i, wide in { 1, 0.45, 0.45 } do
			A.strikes[i] = BossStage.Strike(w, { Color = d.Pale, Wide = wide, First = if i > 1 then "vfx_strike_b" else nil })
		end
		A.drips = BossStage.Drips(w, if few then 2 else #(d.Drips or {}), { Color = d.Pale })
		A.foam = { BossStage.Foam(w, { Color = d.FoamColor or d.Pale }), BossStage.Foam(w, { Color = d.FoamColor or d.Pale, Alpha = 0.55 }) }
		S.crownFire = w.Light(60)
		S.crownFire.Color = d.Light
		S.halo = Shine.Halo(S.crownFire.Parent, { Color = d.Light, Size = 60, Alpha = 0.6 })
		S.gaze = {}
		for name in w.boss.mark do
			if name:sub(1, 3) == "Eye" then
				local p = w.Light(0).Parent
				table.insert(S.gaze, { name = name, p = p, h = Shine.Halo(p, { Color = d.EyeLight or d.Light, Size = d.EyeSize or 15, Alpha = 0.6 }) })
			end
		end
		S.lamp = w.Light(60) -- the way's in 4, under its chin in 6
		S.lamp.Color = d.LampColor or RGB(206, 220, 255)
		S.rims = { w.Light(60), w.Light(60), w.Light(60) } -- two on its flanks, one behind its head
		S.rims[1].Color, S.rims[2].Color, S.rims[3].Color = d.Light, d.High, d.Pale
		S.mawAt = w.Light(0).Parent
		S.maw = Shine.Halo(S.mawAt, { Color = d.High, Size = d.MawSize or 15, Alpha = 0.85 }) -- the light far down in its throat
		A.rings = BossStage.Rings(w, { Color = d.Pale })
		A.landed = w.Emitter(CF(HIGH + V(0, 104, 60)), V(120, 16, 30), { tex = TX.twinkle or TX.glow, book = if TX.twinkle then "loop" else nil, life = NumberRange.new(0.8, 1.6), size = FXKit.seq({ 0, 3.4, 0 }, 1.2), alpha = FXKit.fade(0, 0.1, 0.7), speed = NumberRange.new(2, 9), accel = V(0, 3, 0), color = ColorSequence.new(d.Pale), light = 1 }) -- as the words land
		-- its place and its home are the way's: home(name, cf, k) puts a model into the home
		d.Build(w, S, function(name, cf, k)
			local m = w.Prop(name, cf + HIGH, k)
			table.insert(S.home, m)
			return m
		end)
		return S
	end

	-- the whole picture in one colour: out of the dark at the beginning, white as it swallows us: the cut to its home
	local function pane()
		local gui = Players.LocalPlayer.PlayerGui:FindFirstChild("CineUI")
		if not gui then
			return nil
		end
		local f = Instance.new("Frame")
		f.Name, f.Size, f.BorderSizePixel, f.BackgroundTransparency, f.ZIndex = "BossPane", UDim2.fromScale(1, 1), 0, 1, 2
		f.Parent = gui
		return f
	end

	-- what it shows besides its models: both skies and the strips (Cine/BossFilm loads them ahead, Cine/Sets waits for them behind the cloud)
	function X.Pictures()
		local list = { BossStage.STRANDS, BossStage.FAR, BossStage.SPRAY }
		for _, name in { "vfx_mist", "vfx_shafts", "vfx_strike_a", "vfx_strike_b", "vfx_strike_c", "vfx_arcs", "vfx_plume_fb", "vfx_airring", "vfx_foam", "vfx_blur_fb" } do
			table.insert(list, picture(name))
		end
		for _, sky in { d.HomeSky, d.Sky, d.GreySky or {} } do
			for _, id in sky do
				table.insert(list, "rbxassetid://" .. id)
			end
		end
		return list
	end

	function X.Film(w)
		local me, FX, A = w.Me, w.FX, w.air
		local def, pet = PetsConfig.Get(Id), w.Data.Pets[1] -- the one he got: its size, its colour, its luck
		w.K, w.pane, w.words, w.lit = K, pane(), {}, { 0, 0, 0 }
		w.lat = Lighting.GeographicLatitude
		local mut = PetsConfig.Mutations[pet.MutMod or "None"]
		local tint = mut and PetVisual.MutTint(pet.MutMod)
		if tint then -- a rare one wears its colour, over its own light and shade
			for _, p in w.boss.body do
				p.TextureID, p.Color = "", tint
			end
			w.rare = Instance.new("Model")
			w.rare.Name = "Rare"
			local h = Instance.new("Highlight")
			h.FillColor, h.FillTransparency, h.OutlineTransparency, h.DepthMode, h.Parent = tint:Lerp(WHITE, 0.2), 0.55, 1, Enum.HighlightDepthMode.Occluded, w.rare
			w.rare.Parent = w.Folder
		end

		local cues, shots = {}, {}
		local function cue(t, o)
			o.At = t
			table.insert(cues, o)
		end
		local function sound(t, key, volume, pitch)
			if key then
				cue(t, { Sfx = key, Opts = { Volume = volume, Pitch = pitch } })
			end
		end

		---------------------------------------------------------------- what is heard: the stage's part; d.Sounds has other keys for it, false = none
		local snd = setmetatable(d.Sounds or {}, { __index = { bed = "BedStorm", wake = "CrystalRing", choir = "ChoirSwell", light = "WhooshBig", voice = "VoiceDragon", home = "BedIce", reveal = "RevealSecret" } })
		sound(0, snd.bed, 0.5)
		cue(0, { Sfx = "MusicReveal", Opts = { Land = K.roar } })
		sound(0.3, "StormGust", 0.35)
		sound(K.wake, snd.wake, 0.4, 0.55)
		sound(K.wake + 0.1, snd.choir, 0.35, 0.8)
		sound(K.light - 0.05, snd.light, 0.45, 0.7)
		cue(K.light, { Sfx = "HitSub", Opts = { Volume = 0.5 }, Shake = { 0.6, 0.9 } })
		if not gentle then
			cue(K.bolt, { Sfx = "BoltStrike", Opts = { Volume = 0.8, Pitch = 0.8 }, Shake = { 0.7, 0.35 } })
			sound(K.bolt + 0.12, "EyeOpen", 0.5, 0.7)
			cue(K.roar, { Sfx = snd.voice, Opts = { Volume = 1, Pitch = d.VoicePitch or 0.62 }, Shake = { 1.3, 1 } })
			sound(K.roar + 0.05, "HitBraam", 0.4)
			sound(K.gulp + 0.2, "WhooshBig", 0.5, 0.6)
		end
		sound(K.home - 0.06, "ChoirHit", 0.5)
		cue(K.home, { Keep = true, Do = function()
			FX.Air(d.HomeAir and d.HomeAir() or { tex = TX.dust or TX.glow, Box = V(120, 70, 120), rate = 30, life = NumberRange.new(3, 5), size = FXKit.seq({ 0.3, 0.5, 0.3 }, 0.2), alpha = FXKit.fade(0.2, 0.2, 0.6), speed = NumberRange.new(0.5, 2), accel = V(0, 0.6, 0), light = 0.8, color = ColorSequence.new(d.Pale) })
		end })
		sound(K.home + 0.2, snd.home, 0.4)
		sound(K.word, snd.reveal, 0.6)

		---------------------------------------------------------------- the words, in the air over its head: rarity, name, then money and chance side by side
		local chance = if pet.CountLater then nil -- (Pets/RevealFilm counts up to it after the entrance)
			elseif tonumber(pet.OneIn) and not def.Exclusive then "1 in " .. LuckMath.CardOneIn(LuckMath.ShownOneIn(tonumber(pet.OneIn), pet)) else d.Chance -- (one that is sold says so in its place)
		for _, h in EventsConfig.WinterEgg.Hatch do
			if h.Id == Id then
				chance = EventsConfig.WinterEggPercent(h.Parts)
			end
		end
		local size, name = PetsConfig.Sizes[pet.SizeTier or "Normal"], def.Name
		name = if mut and pet.MutMod ~= "None" then PetsConfig.MutLabel(pet.MutMod) .. " " .. name else name
		name = if size and size ~= PetsConfig.Sizes.Normal then pet.SizeTier .. " " .. name else name
		local money = "$" .. UITheme.fmtShort(ScreenKit.PetIncome({ SpeciesId = Id, SizeTier = pet.SizeTier or "Normal", MutMod = pet.MutMod or "None" })) .. "/s"
		local rows = { { "Rarity", string.upper(def.Rarity), "gold", 0.093, 0.046, 0.5, 0.5 }, { "Name", string.upper(name), "white", 0.156, 0.092, 0.86, 0.5 }, { "Money", money, "cash", 0.225, 0.052, 0.2, if chance then 0.435 else 0.5 } }
		if chance then -- (one that no egg holds has none)
			table.insert(rows, { "Chance", chance, "sky", 0.225, 0.052, 0.2, 0.565 })
		end
		if def.Exclusive then -- what it can do, as on the cards of the other event pets (UI/PetCard)
			local perks = {}
			for k, perk in PetsConfig.Perks(def) do
				perks[k] = perk.Title
			end
			table.insert(rows, { "Perks", table.concat(perks, "     "), "gold", 0.281, 0.042, 0.7, 0.5 })
		end
		for i, q in rows do
			cue(K.word + 0.12 * (i - 1), { Keep = true, Sfx = if i > 1 then "RevealPop" else nil, Opts = { Volume = 0.3, Pitch = 0.85 + 0.08 * i }, Do = function()
				local gui = Players.LocalPlayer.PlayerGui:FindFirstChild("CineUI")
				if not gui or w.words[i] then
					return
				end
				local l = UITheme.label(gui, { Name = "Boss" .. q[1], Text = q[2], Position = UDim2.fromScale(q[7], q[4]), Size = UDim2.fromScale(q[6], q[5]), ZIndex = 6, Stroke = 0.13, Caps = true })
				l:FindFirstChildOfClass("UITextSizeConstraint"):Destroy()
				l:SetAttribute("SculptPaint", q[3])
				l:SetAttribute("SculptGlint", i < 3)
				UITheme.pop(l, 0.3, 0.36)
				w.words[i] = l
				if i == 2 then -- a soft light behind the name, and sparks that rise as it lands
					local g = Instance.new("ImageLabel")
					g.Name, g.BackgroundTransparency, g.Image, g.ImageColor3, g.ImageTransparency, g.ZIndex = "BossGlow", 1, TX.glow or "", d.Light, 0.5, 5
					g.AnchorPoint, g.Position, g.Size, g.Parent = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.16), UDim2.fromScale(0.72, 0.4), gui
					w.words.Glow = g
					A.landed:Emit(math.ceil(22 * FXKit.DeviceScale))
				end
			end })
		end

		---------------------------------------------------------------- how it is seen: 1 to 5 are the way's, 6 and 7 the stage's with the way's places
		local all = d.Shots(w, K)
		all[1].Grade = all[1].Grade or d.Grade
		-- 6: under its chin; first with sky over it for the stroke, then its face, then its throat
		w.lens = d.Lens.To
		all[6] = { Cam = { d.Lens.From, d.Lens.To }, Look = function()
			local h = w.boss.frame[head]
			local at = (if h then h.Position else w.Space * d.Lens.To + V(0, 80, -120)) + UP * ((d.Lens.Sky or 13) - ((d.Lens.Sky or 13) + 2) * smooth(span(w.now or 0, K.bolt + 0.35, K.roar + 0.2))) + (d.Lens.Off or Vector3.zero)
			return if w.throat then at:Lerp(w.throat, smooth(span(w.now, K.gulp, K.gulp + 0.3))) else at
		end, Mm = d.Lens.Mm or { 31, 18 }, Hand = 0.3, Ease = "InOut" }
		-- 7: its home: one slow step back, then it stands still for the words
		local function back(from, to)
			return function()
				local u = span(w.now or 0, K.home, K.still - 0.2)
				return w.Space * (HIGH + from:Lerp(to, 1 - (1 - u) ^ 2))
			end
		end
		all[7] = { Cam = back(H.Cam[1], H.Cam[2]), Look = back(H.Look[1], H.Look[2]), Mm = H.Mm or 15, Grade = d.HomeGrade or { Contrast = 0.08, Saturation = 0.1, In = 0.05 } }
		for i, at in { 0, K.sign, K.light, K.near, K.rise, K.strike, K.home } do
			all[i].At = at
			shots[i] = all[i]
		end
		if d.Cues then
			d.Cues(w, K, cue, sound)
		end

		return {
			Length = K.End, Settle = K.word + 0.4, Shots = shots, Cues = cues,
			Track = d.Track or { { 0, "bossSmall", 0.01 }, { K.light + 0.05, "bossWind", 0.16 }, { K.near + 0.3, "bossAwe", 0.1 } },
			Look = { Sky = 8, Turn = 0, Haze = d.Mist, Cloud = d.DoorCloud or RGB(120, 130, 176), Light = greys, Load = X.Pictures() },
			Start = function()
				me:Mode("idle")
				FX.Air(d.Air())
				if d.Start then
					d.Start(w)
				end
			end,
		}
	end

	------------------------------------------------------------------------------------------------ once a frame, before the bodies

	function X.Step(w, film, dt)
		local S, me = w.Set, w.Me
		local shot = film:Shot()
		local T = film.T
		w.now, w.shot = T, shot
		local home, out = shot == 7, shot ~= 7 and shot ~= 4
		if home and not w.homed then
			w.homed = true
			w.leapt = if T > K.home + 0.3 then os.clock() else nil -- after a tap: the engine takes its time over a new sky, the light of the cut covers that
			Sets.Look({ Light = d.Hall }, 0)
			Lighting.GeographicLatitude = d.HallLat or 62
		end
		local vivid = home or T >= K.bolt
		if vivid and not home and not w.vivid then
			w.vivid = true
			Sets.Look({ Light = colours }, 0.2)
		end
		w.Show(S.out, out)
		w.Show(S.home, home)
		w.Show(S.place, shot <= 3)
		S.mist.Set(if vivid then d.Mist else dull(d.Mist, 0.6), if out then d.MistMuch or 0.5 else 0)

		-- the sign wakes
		local wake = smooth(span(T, K.wake, K.wake + 0.75))
		local beat = 0.93 + 0.07 * math.sin(7 * T)
		w.wake, w.beat = wake, beat
		if not d.Folding then
			local lit = (d.Dead + (1 - d.Dead) * wake) * beat
			for _, p in S.signLit do
				local fire = p.Name:find("GlowFire", 1, true) ~= nil
				p.Color = if fire then d.Sign.Sleep[2]:Lerp(d.Light:Lerp(WHITE, 0.35), lit) else d.Sign.Sleep[1]:Lerp(d.Light, lit)
			end
		end
		local seen = shot <= 3
		S.aura.Show(if seen then 0.12 + 0.88 * wake * beat else 0)
		S.core.Show(if seen then 0.25 + 0.6 * wake else 0)
		S.aura.Size(60 + 150 * wake)
		S.core.Size(12 + 14 * wake)
		S.spark.Brightness = if seen then 0.08 + 0.3 * wake * beat else 0
		d.Step(w, T, shot, K, dt)

		-- him: before the sign; where the way wants him; small before it at home. d.Him gives his place (a CFrame, set space) and what he looks at (V, set space)
		local at, look = CF(d.Stand), d.Sign.At + V(0, 40, 0)
		if home then
			at, look = CF(HIGH + d.Home.Him) * ANG(0, rad(d.Home.HimTurn or -14), 0), HIGH + d.Home.Look[2] + V(0, 22, 0)
		elseif d.Him then
			local a, l = d.Him(w, T, shot, K)
			at, look = a or at, l or look
		end
		me.Feet, me.Look = w.Space * at, w.Space * look
		me:Mode(if shot == 3 and T < K.light + 0.8 then "flare" else "idle")
	end

	------------------------------------------------------------------------------------------------ after them

	local function sky(w, T, shot)
		local s = Lighting:FindFirstChild("FilmSky")
		if not s then
			return
		end
		local ids = if shot == 7 then d.HomeSky elseif T < K.bolt then d.GreySky or d.Sky else d.Sky
		if w.sky ~= ids then
			w.sky = ids
			for i, f in FACES do
				s["Skybox" .. f] = "rbxassetid://" .. ids[i]
			end
		end
		local turn = CFrame.identity
		if shot ~= 7 then
			if d.SkyTurn then -- a sky without an eye overhead: the way turns it itself
				turn = d.SkyTurn(w, T, shot)
			else -- the storm turns round its eye, which is painted at the zenith and tilted to where the picture wants it
				local e = toward(d.Eyes[shot][1], d.Eyes[shot][2])
				turn = CFrame.fromAxisAngle(UP:Cross(e).Unit, math.acos(e.Y)) * ANG(0, 0.6 + 0.11 * T + 0.9 * shot, 0)
			end
		end
		local x, y, z = turn:Inverse():ToOrientation() -- (RareWorldKit's TurnSky: the engine turns it about Y, X, Z of the world)
		s.SkyboxOrientation = -V(math.deg(x), math.deg(y), math.deg(z))
		if w.sun ~= shot and d.Suns[shot] then
			w.sun = shot
			Lighting.ClockTime, Lighting.GeographicLatitude, Lighting.Brightness = d.Suns[shot][1], d.Suns[shot][2], d.Suns[shot][3]
		end
	end

	-- its pose now: what d.Poses has for rising, struck, roaring, swallowing and at home, one into the other, and d.Breath on top
	local function posed(w, m)
		local P, turns, names = d.Poses, {}, {}
		for _, p in P do
			for j in p do
				names[j] = true
			end
		end
		local more = d.Breath and d.Breath(m) or {}
		for j in more do
			names[j] = true
		end
		for j in names do
			local function q(pose, i)
				return P[pose] and P[pose][j] and P[pose][j][i] or 0
			end
			local v = {}
			for i = 1, 3 do
				local x = if m.home then q("home", i) else q("rise", i) + (q("struck", i) - q("rise", i)) * m.struck + (q("roar", i) - q("struck", i)) * m.open + (q("gulp", i) - q("struck", i)) * m.g
				v[i] = x + (more[j] and more[j][i] or 0)
			end
			turns[j] = BossStage.Turn(v)
		end
		return turns
	end

	-- how large it stands in its home: so that the highest of its marks (crown, wing tips) lies right under the words
	function X.Fit(w, root, turns)
		local boss, cam, look = w.boss, H.Cam[2], H.Look[2]
		boss.Stand(root, turns)
		local t = math.tan(math.atan((look.Y - cam.Y) / (cam.Z - look.Z)) + math.atan((0.5 - UNDER) * 2 * math.min(12 / (H.Mm or 15), 0.7))) -- (the engine's lens gets no wider than 70 degrees)
		local k = 2.4
		for name in boss.mark do
			local at = boss.Mark(name) - root.Position
			if at.Y > 30 then
				k = math.min(k, (t * (cam.Z - H.At.Z) - H.At.Y + cam.Y) / (at.Y + t * at.Z))
			end
		end
		table.clear(parts)
		table.clear(places)
		return k
	end

	function X.Late(w, film)
		local S, A, boss = w.Set, w.air, w.boss
		local T, shot = w.now, w.shot
		local lens = workspace.CurrentCamera.CFrame.Position
		sky(w, T, shot)

		w.lit = { 0, 0, 0 } -- eyes, crown, the rest: a way sets it when it shows a piece of the creature in 3 and 4 (w.boss.Only, Hang or Stand)
		if d.Late then
			d.Late(w, T, shot, K, lens)
		end
		local whole = shot >= 5
		local near = 1 - (if gentle then 0 else 0.8) * smooth(span(T, K.gulp, K.gulp + 0.3)) -- close to the lens the light on it would burn its fangs out
		if whole then
			local m = { T = T, home = shot == 7, breath = math.sin(1.7 * T), struck = smooth(span(T, K.bolt, K.bolt + (if gentle then 0.5 else 0.14))), roar = smooth(span(T, K.roar - 0.1, K.roar + (if gentle then 0.9 else 0.16))) }
			m.g = if m.home or gentle then 0 else smooth(span(T, K.gulp, K.gulp + 0.34))
			m.open = if m.home then 0 else m.roar * (1 - m.g)
			m.tremble = if gentle then 0 else m.open * math.sin(38 * T)
			local turns = posed(w, m)
			local root = w.Space * (if m.home then CF(HIGH + d.Home.At) * ANG(0, PI + rad(d.Home.Turn or 0), 0) else d.Root(w, T, shot, K))
			boss.Only(true)
			local k = 1
			if m.home then
				w.homeK = w.homeK or H.Scale or X.Fit(w, root, turns)
				k = w.homeK
			end
			if d.Limbs then -- what the poses cannot say: hands that stay where they hold on
				d.Limbs(w, T, shot, K, turns, root, k)
			end
			boss.Stand(root, turns, k)
			if m.g > 0 then
				-- its mouth comes over the lens: first it is all round the picture, then we are drawn into its throat. out = the way its mouth looks, d.Gape degrees under the way its head looks
				local out = (boss.frame[head] * ANG(rad(-(d.Gape or 48)), 0, 0)).LookVector
				local mouth = boss.Mark("Mouth")
				local far = d.Near or { 21, 4 }
				local shift = (w.Space * w.lens - out * (far[1] - (far[1] - far[2]) * smooth(span(T, K.gulp + 0.3, K.home))) - mouth) * m.g
				w.throat = mouth + shift - out * 20
				table.clear(parts)
				table.clear(places)
				boss.Stand(root + shift, turns)
			end
			w.lit = if m.home then { 1, 0.9 + 0.1 * m.breath, 0.9 + 0.06 * m.breath } else { 0.55 + 0.45 * m.struck, dim[1] + (1 - dim[1]) * m.struck, dim[2] + (0.98 - dim[2]) * m.struck }
			local top = boss.Mark("Crown")
			S.crownFire.Parent.Position = top - UP * 8 + (lens - top).Unit * 6
		elseif w.lit[1] + w.lit[2] + w.lit[3] <= 0 then
			boss.Only(false)
		end
		for _, p in if w.rare then boss.body else {} do -- (what glows stays out of it)
			if p.Parent == w.Folder then
				p.Parent = w.rare
			end
		end
		local eyes, crown, rest = w.lit[1], w.lit[2], w.lit[3]
		local live = 0.94 + 0.06 * math.sin(2.6 * T) -- its light breathes
		boss.Light(if gentle then 0.62 * eyes else eyes, crown * burn * live, rest * burn * live)
		S.crownFire.Brightness = if whole then (if shot == 7 then 0.35 else 0.5) * crown else 0
		S.halo.Show(if whole then (if shot == 7 then 0.4 else 0.75) * crown else 0)
		for _, q in S.gaze do -- the light of its eyes
			q.h.Show(if gentle then 0.25 * eyes else eyes) -- (a kind eye has a pupil, that must be seen)
			if eyes > 0 and boss.frame[boss.mark[q.name][1]] then
				local at = boss.Mark(q.name)
				q.p.Position = at + (lens - at).Unit * 2.5
			end
		end
		for i, l in S.rims do -- two colours on its flanks, a pale one behind its head
			l.Brightness = if shot == 5 then 2.4 elseif shot == 6 then (if i == 3 then 2.6 else 1.5) * near else 0
			if l.Brightness > 0 then
				l.Parent.Position = if i == 3 then boss.frame[head].Position + V(8, 34, -44) else boss.frame[rimOn].Position + (if i == 1 then V(-44, -34, 10) else V(42, -4, -14)) * (d.RimWide or 1)
			end
		end
		local deep = if shot == 6 and not gentle then smooth(span(T, K.roar - 0.05, K.roar + 0.2)) else 0
		S.maw.Show(deep)
		if deep > 0 then
			S.mawAt.Position = (boss.frame[head] * CF(d.Maw or V(0, -5, 1))).Position
			S.maw.Size((d.MawSize or 15) * (1 + 7 * span(T, K.home - 0.42, K.home - 0.06) ^ 2)) -- the light in its throat swells before it is all white
		end
		if shot == 6 then
			S.lamp.Parent.Position, S.lamp.Brightness = boss.Mark("Mouth") + V(-10, -26, 34), (0.3 + 0.3 * eyes) * near * (d.LampMuch or 1)
		elseif shot ~= 4 then
			S.lamp.Brightness = 0
		end
		if #parts > 0 then
			workspace:BulkMoveTo(parts, places, Enum.BulkMoveMode.FireCFrameChanged)
			table.clear(parts)
			table.clear(places)
		end

		------------------------------------------------ the air
		local eye = w.Space:PointToObjectSpace(lens)
		if w.aired ~= shot then -- a new picture: the banks and the light stand anew round what it looks at. The engine's lens is one frame late: it is asked in the next one
			w.aired, w.fresh = shot, 2
			for _, list in { A.banks, A.shafts } do
				for _, m in list do
					m.Show(0)
				end
			end
		end
		w.fresh -= 1
		if w.fresh == 0 then
			local look = w.Space:VectorToObjectSpace(workspace.CurrentCamera.CFrame.LookVector) * V(1, 0, 1)
			look = look.Unit
			local side, floor = look:Cross(UP), if shot == 7 then HIGH elseif shot == 4 then INSIDE else Vector3.zero
			local on = if shot <= 3 then d.Sign.At elseif shot == 7 then HIGH + d.Home.At elseif shot == 4 then nil else d.Root(w, T, shot, K).Position
			local far = if d.Depth and d.Depth[shot] then d.Depth[shot] elseif on then ((on - eye) * V(1, 0, 1)).Magnitude else 0
			local much = d.Banks and d.Banks[shot] or (if far == 0 then { 0, 0, 0 } elseif shot == 7 then { 0.4, 0.16, 0 } elseif shot == 6 then { 0.8, 0.45, 0.15, 0.3 } else { 0.8, 0.5, 0.4, 0.45 }) -- (in 6 its face stays clear)
			local up = math.asin(math.clamp(workspace.CurrentCamera.CFrame.LookVector.Y, -1, 1))
			for i, m in A.banks do
				local q = ({ far + 80, 0.6 * far, 0.8 * far, 0.17 * far + 6 })[i] -- how far away; then how high it is and how high its middle lies
				local high = ({ 200, 0.42 * far, 0.36 * far, 0.62 * q })[i]
				local y = if i == 1 then 52 elseif i == 2 then 0.05 * far else eye.Y - floor.Y + q * math.tan(up + (if i == 3 then -0.12 else -0.46))
				local c, half = (eye + look * q) * V(1, 0, 1) + floor * UP + UP * y, q * 2.1 + 60
				local lean = UP * ({ 0, 0, 0.05, -0.12 })[i] * half
				m.x.Width0, m.x.Width1, m.x.TextureLength = high, high, 2.6 * high
				m.At(c - side * half - lean, c + side * half + lean, 0.02 * half)
				m.Show(much[i] or 0)
			end
			local e = if shot == 7 then V(0.12, 0.9, -0.42) elseif d.EyeAt then d.EyeAt(T, shot) else toward(d.Eyes[shot][1], d.Eyes[shot][2])
			local lit = if far == 0 then 0 else (if shot == 7 then 0.55 else d.ShaftMuch or 0.5)
			for i, m in A.shafts do
				local foot = (eye + look * far * ({ 1.3, 1.5, 1.15 })[i] + side * far * ({ -0.34, 0.42, -0.62 })[i]) * V(1, 0, 1) + floor * UP
				m.x.Width0, m.x.Width1 = 0.26 * far, 0.8 * far
				m.At(eye + e * (3.4 * far + 60), foot)
				m.Show(lit * ({ 1, 0.8, 0.4 })[i])
			end
		end
		A.near(shot ~= 7 and T < (d.Quiet or 99)) -- d.Quiet: the second at which the storm falls silent
		A.floaters.On(shot == 7)
		-- lightning: it calls the sign awake, it stands in the sky as the creature rises, it hits the crown; its light lies on everything for that moment
		local flash, from = 0, nil
		local function strike(i, t0, a, b, much)
			local k = A.strikes[i].Play(T, t0, a, b) * much
			if k > flash then
				flash, from = k, a
			end
		end
		local whole6 = shot == 6 and boss.frame[head] ~= nil and not gentle
		if gentle then
			whole6 = false
		elseif whole6 then
			for i = 1, 3 do -- (into the point: the blow bends its head, and the stroke stays on it)
				strike(i, K.bolt + 0.05 * (i - 1), d.Stroke.From + V(({ 0, -70, 90 })[i], 0, 0), w.Space:PointToObjectSpace(boss.Mark(d.Stroke.To[i]) - UP * 3), if i == 1 then 1 else 0.6)
			end
		elseif shot == 2 and d.Sign.Top then
			strike(1, K.call, d.Sign.Top + V(-110, 210, -50), d.Sign.Top, 0.8)
		elseif shot == 5 then
			strike(1, K.rise + 0.5, V(-130, 330, -330), V(-190, 0, -330), 0.7)
		else
			for i = 1, 3 do
				A.strikes[i].Play(T, 99, UP, Vector3.zero)
			end
		end
		A.flash.Show(flash)
		if from then
			A.flashAt.Position = w.Space * from
		end
		if shot <= 6 and w.flashed ~= flash then
			w.flashed = flash
			Lighting.ExposureCompensation = (d.Storm.ExposureCompensation or 0) + (if FXKit.calm() then 0 else 0.16 * flash)
		end
		-- sparks: on the sign once it is awake, on its crown after the stroke, seldom at home
		local tips, size, much = nil, 0, 0
		if gentle then
			tips = nil
		elseif shot == 2 or shot == 3 and T < K.light + 1 then
			tips, size, much = d.Sign.Tips, d.Sign.Spark or 26, w.wake
		elseif whole6 or shot == 7 then
			tips, size, much = {}, if shot == 7 then 62 else 40, if shot == 7 then 0.7 elseif T > K.bolt + 0.1 then 1 - 0.6 * span(T, K.bolt + 0.5, K.gulp) else 0
			for i = 1, 7 do
				if boss.Has("Tip" .. i) then
					table.insert(tips, w.Space:PointToObjectSpace(boss.Mark("Tip" .. i)))
				end
			end
			if shot == 7 and #tips > 1 then -- at home they leave it at both sides, under the words
				local a, b = tips[1], tips[#tips]
				local out = (b - a).Unit * 16
				tips = { a - out - UP * 22, b + out - UP * 22 }
			end
		end
		A.sparks.Play(T, if tips and #tips > 0 then tips else { UP }, size, if tips then much else 0, eye, if shot == 7 then 0.26 else nil)
		-- its roar, what runs off it, the ground round it
		A.rings.Play(if whole6 then T else -9, K.roar + 0.04, if whole6 then w.Space:PointToObjectSpace(boss.Mark("Mouth")) else UP, eye)
		local wet = {}
		for i, name in d.Drips or {} do
			wet[i] = if whole and boss.Has(name) then boss.Mark(name) else nil
		end
		A.drips.At(wet, shot == 5 or shot == 6 and T < K.roar)
		local ground = if whole and shot < 7 then d.Root(w, T, shot, K).Position * V(1, 0, 1) + UP * (d.FoamAt or 1) else UP
		A.foam[1].Play(if whole and shot < 7 then T else -9, K.rise - 0.05, ground, 40, 118, 3.2)
		A.foam[2].Play(if whole and shot < 7 then T else -9, K.rise + 0.3, ground, 60, 190, 3)

		if w.pane then -- (the first second still carries the hub's bright sky in its haze and reflections: it comes out of the dark)
			w.pane.BackgroundColor3 = if shot == 1 then d.Dark or RGB(20, 26, 66) else d.White or RGB(206, 246, 236)
			w.pane.BackgroundTransparency = if FXKit.calm() and shot > 1 then 1 elseif shot == 1 then 0.35 + 0.65 * smooth(span(T, 0.75, 1.5)) elseif shot == 4 then 0.35 + 0.65 * smooth(span(T, K.near, K.near + 0.32)) elseif shot == 5 then 0.35 + 0.65 * smooth(span(T, K.rise, K.rise + 0.32)) elseif T < K.home then 1 - smooth(span(T, K.home - (if gentle then 0.75 else 0.2), K.home - 0.04)) else smooth(span(T, K.home + 0.05, K.home + 0.6))
			if w.leapt then
				w.pane.BackgroundTransparency = math.min(w.pane.BackgroundTransparency, smooth((os.clock() - w.leapt - 0.3) / 0.35))
			end
		end
	end

	function X.Clean(w)
		if d.Clean then
			d.Clean(w)
		end
		Lighting.GeographicLatitude = w.lat or Lighting.GeographicLatitude
		for _, l in w.words or {} do
			l:Destroy()
		end
		if w.pane then
			w.pane:Destroy()
		end
	end
	return X
end

return BossStage
