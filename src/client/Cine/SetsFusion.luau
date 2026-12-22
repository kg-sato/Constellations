--!nocheck
-- Cine/SetsFusion (2026-12-21, docs/FILM_PLAN.md row 4): three pets become one. He stands on a marble dais in the eye of a
-- storm of three turning walls of cloud. The three pets come as comets from three horizons, the first past the lens, and each
-- lights a feather of the dais. They circle him, spiral up into one knot of light, the sky holds its breath, and the bigger pet
-- opens its wings in the burst that blows the storm open to a clear sky. It drops onto the dais beside him.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local PetsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("PetsConfig"))
local FXKit = require(script.Parent.Parent:WaitForChild("Flight"):WaitForChild("FXKit"))
local Sets = require(script.Parent:WaitForChild("Sets"))

local Fusion = { Slot = "Fusion" }

local R, TX = FXKit.recipe, FXKit.T
local V, CF = Vector3.new, CFrame.new
local smooth, span = Sets.Smooth, Sets.Span
local WHITE, STORM, DEEP, GOLD, LAMP = Color3.new(1, 1, 1), Color3.fromRGB(104, 94, 158), Color3.fromRGB(58, 48, 110), Color3.fromRGB(255, 206, 110), Color3.fromRGB(255, 236, 208)
local ORBIT, APEX, TURN = 46, 36, 2.5 -- the circle they fly, the height they meet at, radians a second round it
local STAND = V(0, 0, 9)
local GEMS = { V(0, 7, -25), V(21, 7, 12), V(-21, 7, 12) }

local EYE = { { 140, 4, 42, 110, 0 }, { 236, 66, 84, 90, 8 }, { 440, 190, 170, 70, 20 } } -- the rings of torn cloud: radius, height, how tall, studs a second, how far they lean in

local WHOLE = { pass = 0.95, join = { 1.75, 2.75, 3.8 }, spiral = 5.1, core = 6.5, burst = 7.3, snap = 7.6, land = 8.35, hero = 9.0, Length = 10.8 }
local SHORT = { pass = -9, join = { -9, -9, -9 }, spiral = 0.3, core = 1.55, burst = 2.0, snap = 2.27, land = 2.95, hero = 3.4, Length = 5.0 }

function Fusion.Build(w)
	local S = { eye = {}, gems = {}, comet = { {}, {}, {} } }
	for i, n in { "FusionEyeA", "FusionEyeB", "FusionEyeC" } do
		local m = w.Prop(n, CF())
		local p = Sets.Parts(m, "TintCloud")[1]
		S.eye[i] = { p = p, size = p.Size, cf = p.CFrame, turn = ({ 0.6, -0.3, 0.14 })[i] }
	end
	local dais = w.Prop("FusionDais", CF() * CFrame.Angles(0, math.pi, 0)) -- the open side of its three winged stones to the camera
	for i = 1, 3 do
		S.gems[i] = Sets.Parts(dais, "Glow" .. i)
	end
	S.ring = Sets.Parts(dais, "GlowR")
	S.pale, S.shaded = dais:FindFirstChild("FusionDais"), Sets.Parts(w.Prop("FusionDaisDusk", CF() * CFrame.Angles(0, math.pi, 0)))[1]
	S.floorAt = S.pale.CFrame
	S.floor = Sets.Parts(w.Prop("SkySea", CF(0, -150, 0)), "TintCloud") -- the bottom of the eye
	S.far = {}
	for i, c in { { 760, 60, -620, 2.2 }, { -820, 140, -300, 2.4 }, { 300, 230, -900, 2.6 }, { -420, 260, 780, 2.2 }, { 880, 200, 360, 2 } } do
		for _, p in Sets.Parts(w.Prop(if i % 2 == 0 then "SkyCloudA" else "SkyCloudB", CF(c[1], c[2], c[3]) * CFrame.Angles(0, i * 1.1, 0), c[4]), "TintCloud") do
			table.insert(S.far, p)
		end
	end
	w.Drift(S.far, 1.2)
	-- torn cloud races round inside the eye, the nearest the fastest; a calmer deck over the rim outlives the storm
	S.streams = {}
	for i, b in EYE do
		S.streams[i] = w.Band({ At = V(0, b[2], 0), R = b[1], H = b[3], Cone = b[5], Lean = CFrame.Angles(0.07 * (i - 2), 0, 0.06), Tex = Sets.CLOUDS, Speed = b[4], Glow = 0.2 })
	end
	S.high = w.Band({ At = V(0, 330, 0), R = 1000, H = 330, Cone = 15, Tex = Sets.CLOUDS, Speed = 45, Glow = 0.2 })
	S.light, S.lamp = w.Light(60), w.Light(60)
	return S
end

-- where comet i is at scene second T: down from its horizon, then round the dais with the others, then up and in
local function circle(K, T, i)
	local v = span(T, K.spiral, K.core)
	local r = ORBIT * (1 - 0.95 * smooth(v))
	local a = TURN * (T - K.spiral) + 9 * v ^ 2.4 + math.max(0, T - K.core) * 16 + math.pi * 2 / 3 * i
	return V(math.sin(a) * r, 11 + 2.5 * math.sin(T * 2.1 + i * 2) * (1 - v) + (APEX - 11) * v ^ 1.4, math.cos(a) * r)
end

local function comet(K, T, i)
	local J = K.join[i]
	if T >= J then
		return circle(K, T, i)
	end
	local at = circle(K, J, i)
	local along = circle(K, J + 0.02, i) - at
	local s = J - T
	return at - V(along.X, 0, along.Z).Unit * (ORBIT * TURN * s + 230 * s * s) + V(0, (if i == 1 then 210 else 100) * s ^ 1.5, 0)
end

local function knotBreaks()
	return FXKit.layers(Sets.Core(44, 26), R.embers(46, 90), R.twinkles(24), Sets.Flutter(TX.feather, 16, 5, 120, WHITE, 45), Sets.Flutter(TX.feather, 20, 5, 130, nil, 45)) -- the new pet's face stays clear
end

local function bolt()
	return FXKit.layers(if TX.lightning then { n = 2, tint = "soft", flash = true, spec = { tex = TX.lightning, light = 1, life = NumberRange.new(0.1, 0.22), size = FXKit.seq({ 90, 100, 96 }, 0.1), alpha = FXKit.fade(0, 0.02, 0.5) } } else nil)
end

-- the pet's name and what it earns now; at = another place for them (the form without a camera)
function Fusion.Words(st, at)
	local d = st.data
	local def, size = PetsConfig.Get(d.SpeciesId), PetsConfig.Sizes[d.SizeTier or ""] or PetsConfig.Sizes.Massive
	st.cine.Title({ Line1 = string.upper((d.SizeTier or "") .. " " .. (def and def.Name or "")), Paint = size.Pair[2], At = at, Size = UDim2.fromScale(0.9, 0.25), Beats = { { Text = "x" .. size.IncomeMult .. " INCOME", Paint = "cash", After = 0.45 } } })
end

function Fusion.Film(w)
	local K, S, me, FX, st, d = if w.Short then SHORT else WHOLE, w.Set, w.Me, w.FX, w.St, w.Data
	local size = PetsConfig.Sizes[d.SizeTier or ""] or PetsConfig.Sizes.Massive
	local def = PetsConfig.Get(d.SpeciesId)
	w.big = Sets.Pet(d.SpeciesId, d.SizeTier, d.MutMod)
	w.small = Sets.Pet(d.SpeciesId, if PetsConfig.Sizes[d.From or ""] then d.From else "Normal", d.MutMod)
	-- a film's pets are larger than life, but keep their true size to each other
	local real = Sets.PetWidth(w.big)
	local wide = math.clamp(real * 1.7, 8, 15)
	local k = wide / real
	w.big.Scale *= k
	w.small.Scale *= k
	w.wide, w.cw = wide, math.max(Sets.PetWidth(w.small), 4)
	w.K, w.pets, w.pet = K, {}, nil
	w.color, w.sizeColor = Sets.RarityColor(w.big.Rarity), size.Pair[2]
	w.landAt = V(0.25 * wide + 3, 0, 5)
	w.away = V(w.landAt.X - 0.5 * wide - 9.5, 0, 0) -- where the burst pushes him: his wings open clear of the pet, and it stands nearer to the lens and towers
	w.lit, w.flash, w.quake, w.settled = { 0, 0, 0 }, 0, 0, false
	-- the comets burn in the pet's own colour (a white pet: its second one). Strong, or the glow turns them white
	local colors = def and def.Colors or { Primary = w.color, Secondary = w.color }
	local h, sat = colors.Primary:ToHSV()
	local hot = Sets.Vivid(if sat > 0.25 then colors.Primary else colors.Secondary, 0.72, 1, 0.88)
	w.hot = hot
	-- the sky behind the storm is the one this pet stands out from: evening gold for a blue or violet one, else clear blue
	local cool = sat > 0.2 and h > 0.42 and h < 0.86
	w.day = if cool then Color3.fromRGB(255, 216, 194) else Color3.fromRGB(228, 235, 255)
	for i, c in S.comet do
		c.fire = FX.Fire(i, { Size = w.cw, Color = hot, Wake = 0.6, Smoke = STORM:Lerp(DEEP, 0.5) })
		c.at, c.dir = comet(K, 0, i), nil
		w.pets[i] = st.pvc.SpawnAerialPet(w.small, w.Space * CF(c.at), 0, { Walk = true, GroundY = w.P(0, 0, 0).Y })
		if w.pets[i] then
			st.pvc.SetRevealAir(w.pets[i], true)
		end
	end
	local shape = if w.pets[1] then w.pets[1]:GetExtentsSize() * (w.big.Scale / w.small.Scale) else V(wide, 1.6 * wide, wide)
	local tall = shape.Y
	w.tall = tall
	Sets.Paint(S.far, STORM:Lerp(WHITE, 0.2))
	Sets.Paint(S.floor, DEEP)

	local cues, shots = {}, {}
	local function shot(o)
		table.insert(shots, o)
	end
	local function cue(t, o)
		if t >= 0 then
			o.At = t
			table.insert(cues, o)
		end
	end
	local function sound(t, key, opts)
		cue(t, { Sfx = key, Opts = opts })
	end
	local function eyes()
		return me.Head.Position
	end
	local function strike(t, x, y, z)
		cue(t, { Sfx = "HitThunder2", Opts = { Volume = 0.5 }, Shake = { 0.35, 0.3 }, Do = function()
			FX.Burst("FusionBolt", bolt, w.P(x, y, z), Color3.fromRGB(190, 170, 255), 1)
			w.flash = 0.5
		end })
	end

	sound(0, "BedStorm")
	sound(0, "CueFusion", { Land = K.burst })
	for i, J in K.join do
		sound(J - 0.75, "WhooshBig", { Land = 0.7 })
		cue(J, { Sfx = "CrystalRing", Opts = { Pitch = 0.8 + 0.2 * i }, Shake = { 0.55, 0.3 }, Do = function()
			w.lit[i] = 1
			local at = w.Space * GEMS[i]
			FX.Stream({ From = function()
				return w.Space * S.comet[i].at
			end, To = function()
				return at
			end, N = 20, Sec = 0.35, Over = 0.25, Arc = 8, R = 3, Size = { 0.5, 1.3 }, Near = 20, Colors = { hot, WHITE }, Glow = true })
			FX.Burst("FusionGem", function()
				return FXKit.layers(Sets.Core(22), R.embers(16, 30), R.twinkles(12))
			end, at, hot, 1)
		end })
		sound(J, "SpiritCall", { Volume = 0.5, Pitch = 0.9 + 0.1 * i })
	end
	-- the pull
	sound(K.core - 4, "RiserLong", { Land = 4 })
	sound(K.core - 1.5, "RiserShort", { Land = 1.5, Volume = 0.6 })
	cue(K.spiral + 0.25, { Sfx = "TornadoLoop", Opts = { FadeIn = 0.4, For = K.core - K.spiral - 0.3 }, Do = function()
		FX.Stream({ From = function()
			return w.P(0, 14, 0)
		end, To = function()
			return w.P(0, APEX, 0)
		end, N = 56, Sec = 0.75, Over = 0.7, Arc = 26, R = 150, Size = { 0.7, 2.1 }, Near = 34, Colors = { hot, WHITE, STORM:Lerp(WHITE, 0.4) }, Glow = true })
	end })
	cue(K.core, { Sfx = "Hush", Opts = { For = K.burst - K.core, To = 0.04 }, Do = function()
		FX.Burst("FusionCore", function()
			return FXKit.layers(R.twinkles(10), if TX.star4 then { n = 1, tint = "soft", flash = true, spec = { tex = TX.star4, light = 1, life = NumberRange.new(0.7), size = FXKit.seq({ 34, 22, 9 }), alpha = FXKit.fade(0, 0.1, 0.8), rot = NumberRange.new(0), spin = NumberRange.new(60) } } else nil)
		end, w.P(0, APEX, 0), hot, 1)
	end })
	sound(K.core + 0.15, "Heartbeat", { Volume = 0.6, Over = true }) -- the one thing heard in the silence
	for _, x in if w.Short then {} else { { 0.18, -64, 34, 170 }, { 0.5, 92, 26, 160 } } do -- lightning without its thunder, in the wall behind his face
		cue(K.core + x[1], { Do = function()
			FX.Burst("FusionBolt", bolt, w.P(x[2], x[3], x[4]), Color3.fromRGB(190, 170, 255), 1)
			w.flash = 0.4
		end })
	end
	-- the burst: from here on there is one pet
	cue(K.burst, { Keep = true, Do = function()
		for i, m in w.pets do
			st.pvc.RemoveRevealPet(m)
			w.pets[i] = nil
		end
		w.pet = st.pvc.SpawnAerialPet(w.big, w.Space * CF(0, APEX - 0.45 * tall, 0) * CFrame.Angles(0, math.pi, 0), 0, { Walk = true, GroundY = w.P(0, 0, 0).Y })
		if w.pet then
			st.pvc.SetRevealAir(w.pet, true)
		end
		w.lit = { 1, 1, 1 }
		Sets.Look(w.dawn, 0.5)
	end })
	cue(K.burst, { Sfx = "HitBoom", Shake = { 1.8, 0.7 }, Do = function()
		w.Flash(hot:Lerp(WHITE, 0.5), 0.28)
		local at = w.P(0, APEX, 0)
		FX.Burst("FusionBurst", knotBreaks, at, w.sizeColor, 1)
		FX.Ring({ At = at, R0 = 2.4 * tall + 8, R1 = 190, Sec = 0.9, H = 28, Color = hot, Floor = false })
		for _, gem in GEMS do -- the three stones have given their light: they break with the storm
			FX.Chunks({ At = w.Space * gem, N = 7, R = 2, Dir = V(0, 1, 0), Spread = 1, Speed = 40, Size = { 0.5, 1.5 }, Life = 1.4, G = 60, Colors = { hot, WHITE }, Glow = true })
		end
		FX.Chunks({ At = at, N = 16, R = 3, Speed = 150, Size = { 0.5, 1.4 }, Near = 20, Life = 0.9, G = 46, Drag = 1.1, Colors = { hot, w.sizeColor }, Glow = true })
		FX.Chunks({ At = at, N = 18, R = 5, Speed = 140, Size = { 0.7, 2 }, Near = 20, Life = 0.9, G = 46, Drag = 1.1, Colors = { hot, w.sizeColor, GOLD, w.day } })
		FX.Dust({ At = w.P(0, -10, 0), N = 26, R = 70, Out = 190, S0 = 22, S1 = 70, Life = 1.8, Color = w.day, Alpha = 0.45, Rise = 10 })
		w.flash = 1
	end })
	sound(K.burst, "HitMagic")
	sound(K.burst, "ChoirHit")
	sound(K.burst + 0.03, "HitThunder1", { Volume = 0.7 })
	sound(K.snap, "WingFlapBig")
	sound(K.snap + 0.05, "PetJoy")
	sound(K.land - 0.6, "WhooshBig", { Land = 0.6 })
	cue(K.land, { Keep = true, Do = function()
		if w.pet then
			st.pvc.SetRevealAir(w.pet, false)
			st.pvc.SetRevealPose(w.pet, "hop")
		end
	end })
	sound(K.land - 0.2, "Hush", { For = 0.22, To = 0.25, FadeOut = 0.08 })
	sound(K.land, "HitCrater", { Volume = 0.6 })
	cue(K.land, { Sfx = "LandingBoom", Shake = { 2.2, 0.75 }, Do = function()
		local p = w.Space * w.landAt
		FX.Burst("FusionLand", function()
			return FXKit.layers(Sets.Core(20), R.embers(16, 40), R.twinkles(10))
		end, p + V(0, 1, 0), w.sizeColor, 1)
		FX.Ring({ At = p, R0 = 0.35 * wide, R1 = 64, Sec = 0.7, H = 9, Color = w.sizeColor })
		-- the whole crater feels it: stone and cloud shaken loose above come down round them
		FX.Chunks({ At = p + V(0, 58, -14), N = 20, R = 40, Dir = V(0, -1, 0), Spread = 0.4, Speed = 24, Size = { 0.6, 1.9 }, Near = 16, Life = 1.7, G = 80, Colors = { WHITE, w.day, Color3.fromRGB(226, 218, 240) } })
		w.quake = 1
		FX.Chunks({ At = p, N = 28, R = 0.3 * wide, Dir = V(0, 1, 0), Spread = 1.1, Speed = 52, Size = { 0.4, 1.2 }, Near = 16, Life = 1.3, G = 90, Colors = { WHITE, Color3.fromRGB(226, 218, 240), GOLD } })
		FX.Dust({ At = p + V(0, 0.6, 0), N = 22, R = 0.4 * wide, Out = 28, S0 = 3, S1 = 8, Life = 1.2, Color = w.day, Alpha = 0.45, Clear = V(0, 0, 1) })
		w.flash = 0.6
	end })
	cue(K.hero, { Keep = true, Do = function()
		Fusion.Words(st)
	end })
	sound(K.hero, "Fanfare", { Volume = 0.6 })
	cue(K.hero + 0.15, { Sfx = "SparkleRise", Do = function()
		if w.pet then
			st.pvc.SetRevealPose(w.pet, "hop") -- its own trick jumps higher than the picture, behind the letters
		end
		FX.Burst("FusionHero", function()
			return FXKit.layers(R.confetti(26, w.sizeColor, GOLD, 34), R.twinkles(14))
		end, w.Space * (w.landAt + V(0, 0.5 * tall, 0)), w.sizeColor, 1)
	end })

	local face = { Cam = { V(2.3, 4.6, 2.4), V(1.6, 4.4, 3.4) }, Look = eyes, Mm = { 48, 60 }, Hand = 0.4, Soft = 0.2, Ease = "InOut" }
	local feet = { Cam = { V(5, 1.2, 28), V(2.6, 1, 25) }, Look = { V(0, 13, 2), V(0, 23, 0) }, Mm = { 23, 18 }, Roll = { 0, 8 }, Hand = 0.45, Ease = "InOut" }
	-- it hangs in the light, whole in the picture; the lens waits at its feet, and it comes down and stands over him
	local burst = { Cam = { V(5, 31, 2 * tall), V(2, 15, 2.35 * tall + 2) }, Look = { V(0, APEX, 0), V(0, APEX - 0.05 * tall, 0) }, Mm = { 34, 30 }, Ease = "Out", Grade = { Tint = WHITE:Lerp(w.day, 0.3), Contrast = 0.12, Saturation = 0.15, In = 0.1 } }
	-- low at its feet, the crown just under the bar; the landing shoves the lens back, and it goes on back until the name has its place over the pet
	local L = w.landAt
	local near, aim = Sets.Frame({ Eye = 1.4, Mm = 20, Top = tall, Front = 0.4 * shape.Z, FeetAt = 0.86, TopAt = 0.11, From = 0.5 * wide + 5 + 0.5 * tall })
	local far, high = Sets.Frame({ Eye = 1.8, Mm = 20, Top = tall, Front = 0.4 * shape.Z, Near = 7, FeetAt = 0.88, TopAt = 0.35, From = math.max(1.2 * wide + 8, near + 2) })
	local half = 0.45
	local land = { Cam = function()
		local u = smooth(span(w.Film.T, K.land, K.hero)) * half
		return w.Space * V(L.X + 0.25 * wide + 2 - 2 * u, 1.4 + 0.4 * u, L.Z + near + (far - near) * u)
	end, Look = function()
		return w.petAt and w.petAt.Position + V(-0.24 * wide, aim + (high - aim) * half * smooth(span(w.Film.T, K.land, K.hero)), 0) or w.P(0, APEX, 0)
	end, Mm = 20, Hand = 0.5 }
	local hero = { Cam = { V(L.X + 0.25 * wide + 1.1, 1.58, L.Z + near + (far - near) * half), V(L.X + 0.05 * wide, 1.8, L.Z + far) }, Look = { V(L.X - 0.24 * wide, aim + (high - aim) * half, L.Z), V(L.X - 0.34 * wide, high, L.Z) }, Mm = 20, Ease = "Out", Hand = 0.15, Grade = { Tint = WHITE:Lerp(w.day, 0.2), Contrast = 0.06, Saturation = 0.12, In = 0.5 } }
	local stormy = { Tint = Color3.fromRGB(214, 206, 255), Contrast = 0.16, Saturation = -0.05, In = 0.1 }
	local function put(o, t)
		o.At = t
		shot(o)
	end
	if w.Short then
		sound(0, "WhooshBig")
		put({ Cam = function()
			local b = 0.6 - 0.5 * w.Film.T
			return w.P(math.sin(b) * 62, 13, math.cos(b) * 62)
		end, Look = { V(0, 9, 5), V(0, 15, 0) }, Mm = { 26, 24 }, Hand = 0.25, Grade = stormy }, 0)
		w.feetAt = 0.95
		put(feet, w.feetAt)
		put(burst, K.burst - 0.06)
		put(land, K.snap + 0.2)
		put(hero, K.hero)
	else
		-- 1: down over the storm's rim into its eye; the first comet goes past the lens
		local by = comet(K, K.pass, 1) + V(-4, -9, 9)
		strike(0.35, 330, 70, -210)
		sound(K.pass - 0.45, "WhooshBy", { Land = 0.45 })
		cue(K.pass, { Shake = { 0.8, 0.35 } })
		put({ Cam = { by + V(-46, 6, 30), by + V(40, -34, -24) }, Look = { V(0, 170, 0), V(0, 16, 6) }, Mm = { 22, 27 }, Hand = 0.2, Ease = "Move", Grade = stormy }, 0)
		-- 2: his face from the edge of the dais: the first sweeps round behind him, the second goes past the lens
		put({ Cam = { V(-37, 4, -13), V(-35, 4.6, -11) }, Look = { V(0, 6, 9), V(-1, 5.4, 9) }, Mm = { 46, 60 }, Hand = 0.5 }, 1.55)
		sound(K.join[2] - 0.4, "WhooshBy", { Land = 0.35, Volume = 0.7 })
		strike(2.3, 330, 60, 260)
		-- 3: ahead of the third, the pet's face before its fire. A still lens (Reduced Motion) would lose it at once: 4 comes sooner there
		sound(2.85, "WhooshFast")
		local chase = { Cam = function()
			local c = S.comet[3]
			local d = c.dir or V(-1, 0, 0)
			return w.Space * (c.at + d * (w.cw * 1.4 + 8) + d:Cross(V(0, 1, 0)).Unit * (w.cw * 0.7 + 5) + V(0, 1.5, 0))
		end, Look = function()
			local c = S.comet[3]
			return w.Space * (c.at + (c.dir or V(-1, 0, 0)) * (w.cw * 0.6) + V(0, w.cw * 0.12, 0))
		end, Mm = { 27, 34 }, Hand = 0.7, Roll = { -6, 5 }, Ease = "Linear" }
		if not w.Calm then
			put(chase, K.join[2] + 0.06)
		end
		-- 4: they circle him
		sound(4.0, "WhooshLow")
		put({ Cam = function()
			local t = if w.Calm then 0.7 else w.Film.T - 4
			local b = 0.45 - 0.42 * t -- between the two stones in front
			return w.P(math.sin(b) * 63, 15 - 3 * t, math.cos(b) * 63)
		end, Look = { V(0, 7, 7), V(0, 10, 5) }, Mm = 27, Hand = 0.25, Ease = "Linear" }, if w.Calm then K.join[2] + 0.06 else 3.95)
		strike(4.7, 260, 80, -380)
		w.feetAt = 5.35
		put(feet, w.feetAt)
		put(face, K.core)
		put(burst, K.burst)
		put(land, K.snap + 0.3)
		put(hero, K.hero)
	end
	local track = if w.Short then { { 0, "reachUp", 0.05 }, { K.core, "gasp", 0.2 }, { K.burst, "shield", 0.08 }, { K.snap + 0.1, "brace", 0.2 }, { K.land - 0.02, "shield", 0.08 }, { K.land + 0.25, "stand", 0.2 }, { K.hero + 0.05, "heroRise", 0.3 }, { K.hero + 1.05, "heroHips", 0.4 } }
		else { { 0, "stand", 0.01 }, { 1.5, "gasp", 0.2 }, { 2.15, "reachOut", 0.35 }, { 2.75, "shield", 0.12 }, { 3.3, "reachUp", 0.4 }, { 5.2, "cheer", 0.6 }, { K.core - 0.1, "stand", 0.3 }, { K.burst, "shield", 0.07 },
			{ K.snap + 0.1, "gasp", 0.25 }, { K.land - 0.04, "shield", 0.08 }, { K.land + 0.3, "stand", 0.2 }, { K.hero + 0.05, "heroRise", 0.3 }, { K.hero + 1.15, "heroHips", 0.4 } }
	w.dawn = { Sky = if cool then 11 else 1, Turn = 0, Haze = w.day, Light = { ClockTime = 9.6, Brightness = 1.45, ExposureCompensation = -0.12, FogEnd = 9000, -- the marble must not outshine the pet
		Ambient = if cool then Color3.fromRGB(126, 106, 112) else Color3.fromRGB(104, 108, 134), OutdoorAmbient = if cool then Color3.fromRGB(148, 126, 130) else Color3.fromRGB(124, 130, 158), AtmosphereDensity = 0.2,
		AtmosphereColor = if cool then Color3.fromRGB(255, 226, 200) else Color3.fromRGB(205, 226, 255), AtmosphereDecay = if cool then Color3.fromRGB(214, 160, 140) else Color3.fromRGB(130, 170, 230) } }
	return {
		Length = K.Length, Settle = K.hero + 0.5, Track = track, Shots = shots, Cues = cues,
		Slow = { { At = K.burst + 0.1, Speed = 0.19, For = if w.Short then 0.7 else 1.1, In = 0.06, Out = 0.12 } },
		Look = { Sky = 3, Turn = 0, Haze = STORM, Cloud = Color3.fromRGB(198, 190, 236), Light = { ClockTime = 15.6, Brightness = 1.7, ExposureCompensation = 0, FogEnd = 9000, Ambient = Color3.fromRGB(92, 86, 140), OutdoorAmbient = Color3.fromRGB(104, 100, 156),
			AtmosphereDensity = 0.26, AtmosphereColor = Color3.fromRGB(150, 140, 205), AtmosphereDecay = Color3.fromRGB(60, 50, 110) } },
		Start = function()
			FX.Air({ tex = TX.line or TX.spark, Box = V(150, 80, 150), rate = 40, life = NumberRange.new(0.5, 0.9), size = FXKit.seq({ 0, 2.2, 0 }, 0.4), alpha = FXKit.fade(0.3, 0.2, 0.6), speed = NumberRange.new(60, 110), orient = Enum.ParticleOrientation.VelocityParallel,
				spread = Vector2.new(12, 12), dir = Enum.NormalId.Left, color = ColorSequence.new(WHITE) })
			me:Mode("idle")
		end,
	}
end

function Fusion.Step(w, film, dt)
	local T, K, S, me, st = film.T, w.K, w.Set, w.Me, w.St
	w.flash, w.quake = math.max(0, w.flash - dt * 2.6), math.max(0, w.quake - dt * 1.3)
	local gold = smooth(span(T, K.burst, K.burst + 0.35))
	-- the storm turns; the burst blows it wide and into daylight
	local tint = STORM:Lerp(WHITE, w.flash * 0.35):Lerp(w.day, gold)
	local blow = 1 + 0.32 * (1 - (1 - span(T, K.burst, K.burst + 1.3)) ^ 3)
	for i, e in S.eye do
		e.p.CFrame = w.Space * CFrame.Angles(0, e.turn * T * (1 + 0.6 * span(T, K.spiral, K.core)), 0) * w.Space:Inverse() * e.cf - V(0, 34 * (blow - 1) + 7 * w.quake * math.sin(T * 34 + i * 2), 0)
		if e.k ~= blow then
			e.k, e.p.Size = blow, e.size * V(blow, 1, blow)
		end
		e.p.Color = if i == 1 then tint:Lerp(WHITE, 0.14) elseif i == 3 then tint:Lerp(DEEP, 0.4 * (1 - gold)) else tint
	end
	local flare = math.floor(w.flash * 6) / 6 -- in steps: a beam is only written when its colour changes
	local eye = w.Space:PointToObjectSpace(workspace.CurrentCamera.CFrame.Position)
	local out = math.sqrt(eye.X * eye.X + eye.Z * eye.Z)
	for i, b in S.streams do -- one the lens flies through opens before it: so near it would be a haze over the whole picture
		b.Set(STORM:Lerp(WHITE, 0.3 + 0.5 * flare), (0.86 - 0.12 * i) * (1 - gold) * smooth((math.abs(out - EYE[i][1]) - 14) / 46))
	end
	S.high.Set(STORM:Lerp(WHITE, 0.35 + 0.3 * flare):Lerp(WHITE, gold), 0.55)
	if gold > 0 and w.farGold ~= gold then
		w.farGold = gold
		Sets.Paint(S.far, tint)
		Sets.Paint(S.floor, DEEP:Lerp(w.day, gold))
	end
	-- the light draws in to the comets: from the cut to their last ride on the marble stands in shade. The pale one burnt out to white
	-- beside the lens, and again in the morning
	local dusk = T >= w.feetAt
	if dusk ~= w.dusk then
		w.dusk = dusk
		S.pale.CFrame, S.shaded.CFrame = S.floorAt - V(0, if dusk then 4000 else 0, 0), S.floorAt - V(0, if dusk then 0 else 4000, 0)
	end
	for i, g in S.gems do
		for _, p in g do
			p.Color, p.Transparency = Color3.fromRGB(122, 106, 214):Lerp(w.hot, w.lit[i]):Lerp(WHITE, w.flash * 0.6), if T < K.burst then 0 else 1
		end
	end
	Sets.Paint(S.ring, Color3.fromRGB(70, 60, 110):Lerp(w.hot, (w.lit[1] + w.lit[2] + w.lit[3]) / 3):Lerp(GOLD, gold))
	-- the three comets, and the knot they make
	for i, c in S.comet do
		local on = T < K.burst
		if not on then
			c.fire.Set(w.P(0, APEX, 0), false, nil)
		else
			local at = comet(K, T, i)
			local dir = comet(K, T + 0.02, i) - at
			dir = if dir.Magnitude > 1e-3 then dir.Unit else V(0, 0, -1)
			c.at, c.dir = at, dir
			local cf = w.Space * CFrame.lookAlong(at, dir) * CFrame.Angles(0, 0, if T > K.join[i] then 0.55 else 0.2 * math.sin(T * 3 + i))
			c.fire.Set(w.Space * (at - dir * (0.45 * w.cw)), true, w.Space:VectorToWorldSpace(dir))
			if w.pets[i] then
				st.pvc.MoveRevealPet(w.pets[i], cf * CF(0, -0.5 * w.cw, -0.6 * w.cw), true) -- its face goes before the fire
			end
		end
	end
	S.light.Color = w.hot
	S.light.Parent.Position = w.Space * V(0, 14, 6)
	S.light.Brightness = if T < K.burst then 0.4 + 1.5 * span(T, K.spiral, K.core) + 1.3 * w.flash else 0
	-- in its own shade the new pet's colours turned to dark red and blue: a warm light goes down with it, between it and the lens. It
	-- burns before the pet is there: on a phone a lamp reaches the picture late
	S.lamp.Color = LAMP
	S.lamp.Parent.Position = (if w.petAt then w.petAt.Position else w.P(0, APEX - 0.45 * w.tall, 0)) + V(0.25 * w.tall + 2, w.tall * (span(T, K.snap, K.land) - 0.45), 0.55 * w.tall + 6)
	S.lamp.Brightness = if T < K.core then 0 else (1.2 + w.tall / 22) * (1 - 0.86 * smooth(span(T, K.land - 0.4, K.land)))

	-- the new pet: it hangs in the light, then drops onto the dais
	if w.pet then
		local u = span(T, K.snap, K.land)
		local from = V(0, APEX - 0.45 * w.tall + 1.5 * span(T, K.burst, K.snap), 0) -- its middle where the knot was
		local p = from:Lerp(w.landAt, u) + V(0, 9 * math.sin(math.pi * u) * (1 - u), 13 * math.sin(math.pi * u))
		p = V(p.X, if u > 0 then w.landAt.Y + (p.Y - w.landAt.Y) * (1 - u ^ 2.2) else p.Y, p.Z)
		w.petAt = w.Space * CF(p) * CFrame.Angles(0, math.pi + 0.28 * smooth(u), 0) * CFrame.Angles(0.35 * math.sin(math.pi * math.min(1, u * 1.2)), 0, 0)
		if not w.settled then -- from its landing on it stands by itself
			st.pvc.MoveRevealPet(w.pet, w.petAt, true)
			w.settled = T > K.land
		end
	end

	-- him: at the middle, then pushed back by the light
	local push = 1 - (1 - span(T, K.burst, K.snap + 0.2)) ^ 2
	local turn = smooth(span(T, K.land - 0.35, K.hero - 0.1))
	me.Feet = w.Space * CF(STAND:Lerp(w.away, push)) * CFrame.Angles(0, -math.rad(150) * turn, 0)
	me.Look = if T < K.join[1] - 0.3 then w.Space * S.comet[1].at elseif T < K.join[2] then w.Space * S.comet[2].at elseif T < K.join[3] then w.Space * S.comet[3].at
		elseif T < K.burst then w.P(0, APEX, 0) elseif w.petAt then w.petAt.Position + V(0, 0.45 * w.tall, 0) else nil
	if T >= K.burst and T < K.snap + 0.1 then
		me:Mode("shake")
	elseif T >= K.snap + 0.1 then
		me:Mode("flare")
	end
end

function Fusion.Clean(w)
	for _, m in w.pets do
		w.St.pvc.RemoveRevealPet(m)
	end
	if w.pet then
		w.St.pvc.RemoveRevealPet(w.pet)
		w.pet = nil
	end
	table.clear(w.pets)
end

return Fusion
