--!strict
-- LookUp (31 December 2026; owner: "change alot of the pov / looks of the reveals so that legendary or mythic and higher have the same type of first person
-- looking up as the boss reveals"): the heart of the eleven films from Legendary up. The lens is HIS eyes, low on the ground and tilted up, and the pet is a giant
-- over him. He himself is not in these pictures (he looks); in the world's last picture, `two`, he stands beside it and sees how big it really is.
-- Five beats, each a shot of the world's plan under a name of the world's own:
--   shade   the world lies in deep shade and it is only a dark body with bright edges, far too big; its eyes open high above
--   come    it steps, drops, swoops or rises before us: the ground shakes, wind and dust go past the lens
--   bend    it sets a paw down beside us and its head comes down to us, eye to eye
--   roar    it rears and does its signature move at us, and with that the light comes up
--   hero    we still stand at its foot; it fills two thirds of the picture, in full light from one side, its name and number stand in clear air
-- The light is the picks' (Pets/PickStage: "dark, but never a cut-out"): about a third of the world's brightness in its deepest colour, the sun low behind the
-- creature, lamps on its edges, its rarity's light from below, mist and rays between it and us (the pieces of Cine/BossStage). It lies over whatever light the
-- world asks for meanwhile (env.Light), and all of it is back for the last picture.
-- birth = shade and come in ONE shot, for the worlds whose light breaks out in the middle of it (Snap = that second in it; before the second Out the
-- little storm cloud is still there and the giant is not). loom = the shape stays over us while the world does something with it (Mythic: its wings of fire).
-- How it moves depends on what it is (WAYS: it walks, flies, swims or slithers; two ways each) and on the film's number (env.Take.N), so two films in a row differ.
-- The gentle animals (GENTLE, the list of tools/art/beasts_voxel/_step.py) do not roar: they bend down, nuzzle at the lens, and their light is warm.
--
--   local up = LookUp.New(env, set, PLAN, o)      in Prepare: builds the giant (env.Twin), measures it and fits it to the hero picture
--       o.Shots = { shade = "shade", come = "come", bend = "bend", roar = "roar", hero = "hero" }     beat -> the world's shot; a beat left out is not in this film
--                 { birth = "nova", bend = "bend", hero = "hero" }, Snap = 1.3
--       o.Above   it comes down out of the sky as a shape (else what cannot fly rises from behind the ground)
--       o.Rim     the light on its edges and behind it        o.Under  its rarity's light from below (the rarity's own)   o.Key    the lamp on its face
--       o.Deep    the colour the world's shade has            o.Night  how dark it gets (1)
--       o.Haze    how thick the air is in the shade (0.3; a black sky turns grey in it)
--       o.Dust    ColorSequence of what its feet throw up     o.Wind   ColorSequence of what goes past the lens         o.Bright how strong the lamp is (1)
--   up.Dress(options)             in Film, before PLAN:Film: puts its Shots and Cues in. The world's own cues for these shots stay: sky, light, sound
--   up.Off()                      the light back at once (Kit.Clean calls it)
--   up.Step(w, shot, dt)          in Step, after everything the world does with env.Pet and AvatarAt, before set:Flush
--   up.At, up.Mid, up.High, up.K  where its feet are now; the middle of the dark shape; how tall it is; how many times the pet's size
--   up.On                         one of its shots is running: the world hides what shows him or the small pet (a mirror in the water ...)
-- All places in set space; the lens stands at LENS and looks toward -Z, so what a world puts behind the pet stands behind the giant too (Kit.Behind).
local Lighting = game:GetService("Lighting")
local Workspace = game:GetService("Workspace")

local Client = ((script.Parent :: Instance).Parent :: Instance).Parent :: Instance
local PetVisualController = require(Client:WaitForChild("PetVisualController") :: ModuleScript) :: any
local Kit = require((script.Parent :: Instance):WaitForChild("RareWorldKit") :: ModuleScript) :: any
local Hero = require((script.Parent :: Instance):WaitForChild("HeroShots") :: ModuleScript) :: any
local Air = require(Client:WaitForChild("Cine"):WaitForChild("BossStage") :: ModuleScript) :: any -- (its mist, rays, strokes)
local FXKit = Kit.FX
local T = FXKit.T

local M = {}
local V, CF, ANG = Vector3.new, CFrame.new, CFrame.Angles
local rad, sin, cos, atan, atan2, exp = math.rad, math.sin, math.cos, math.atan, math.atan2, math.exp
local WHITE = Color3.new(1, 1, 1)
local BELOW = CF(0, -260, 0) -- it waits under the plain: straight from nowhere its body comes in a few frames after its eyes

local LENS = V(0, 4.6, 52) -- his eyes
M.LENS = LENS
local FRONT = 19 -- in the hero picture its foremost point is so far from them, studs
local TOP = 0.09 -- its crown begins there in the picture, from the top (the rarest tiers' border hangs into it: 0.13)
local FACE, FACE_PHONE = 0.39, 0.32 -- and its eyes are no lower than this: its card begins at 0.65, a phone's at 0.55
local FLAT, STEEP = 28, 35 -- how far up he looks at it, degrees: from there on the ground is out of the picture, so one with a low head can be lifted
local MIDDLE = 0.43 -- and it stands there from the left: the number is at the right

local GENTLE = " AngelCapybara DewdropCapybara PlanetOtter SlumberKoala BlazePanda BlossomSloth SirenManatee OracleDolphin SnowPenguin EarthdiverBeaver TidepoolPlatypus StarhopKangaroo RunetailSquirrel "
	.. "StaticHedgehog RadiantLlama NeonAxolotl RingletSeal ZenithGiraffe "
local SLITHERS = " TeslaEel TwinkleSeahorse CircuitCobra SingularitySerpent CapricornSeagoat CrownQuetzal AuroraWyrm EmberWyrm NovaCaterpillar IcefallKoi "
-- from straight before them only a forehead or a beak is seen: these stand turned to one side, degrees (the whale only as it bends down: its teeth are for the front)
local ASIDE: { [string]: number } = { OracleDolphin = 30, HalcyonKingfisher = 38 }
local ASIDE_BEND: { [string]: number } = { CrystalWhale = 36 }
-- from how far over its face's straight line we look at it when it bends down to us, degrees, so that no snout, brow or crest hides its eyes; 0 for the others
-- (measured with rays through the models, 31 December 2026: above 0 the snout is in the way from below, under 0 a crest or a brow from above)
local FACE_AT: { [string]: number } = {
	DaybreakSunfish = -10, TeslaEel = -10, BalloonPiglet = 5, GravitonHippo = 5, AstroCat = 10, CrystalWhale = 10, DipperPelican = 10, PiscesTwins = 10, PolarisBear = 15, DeepjawCroc = 20, BeamCow = 5,
}

local function has(list: string, name: string): boolean
	return string.find(list, " " .. name .. " ", 1, true) ~= nil
end

-- a turn of its body: nose up, to its left, over to its right side, degrees
local function turn(pitch: number, yaw: number?, roll: number?): CFrame
	return ANG(rad(pitch), rad(yaw or 0), rad(roll or 0))
end

local function bezier(a: Vector3, b: Vector3, c: Vector3, u: number): Vector3
	return a:Lerp(b, u):Lerp(b:Lerp(c, u), u)
end

-- how it comes ----------------------------------------------------------------------------------------------------------------
-- each: (u = 0..1 of the beat, S) -> where its feet are against the place it comes to, its turn (nose up, yaw, roll), how far it has walked.
-- Hits = the shares of the beat at which it shakes the ground, and how hard. Air = its legs are in the air until then. S.Back = from how far behind it comes;
-- S.Here = the shape has stood there before our eyes (birth), so it sets out from where it stood
local WAYS: { [string]: any } = {}

WAYS.stride = { Hits = { { 0.4, 0.8 }, { 0.84, 1.2 } }, Sound = "step", Go = function(u: number, S: any): (Vector3, CFrame, number)
	local p = 0.5 * Kit.smooth(u, 0.06, 0.42) + 0.5 * Kit.smooth(u, 0.48, 0.86)
	return V(0, 0, -S.Back * (1 - p)), CFrame.identity, S.Back * p
end }
WAYS.drop = { Hits = { { 0.4, 1.7 } }, Air = 0.4, Sound = "step", Go = function(u: number, S: any): (Vector3, CFrame, number)
	local f = math.min(u / 0.4, 1)
	local sit = Kit.Surge(u, 0.42, 0.02, 7) * (if u < 0.4 then 0 else 1) -- it goes into its knees and comes up
	local up = if S.Here then 4 * 26 * f * (1 - f) else 120 * (1 - f * f) -- it leaps, or falls out of the sky
	return V(0, up - 0.1 * S.High * sit, -(if S.Here then S.Back else 10) * (1 - f)), turn(14 * (1 - f) - 9 * sit), 0
end }
WAYS.swoop = { Hits = { { 0.7, 0.9 } }, Air = 0.72, Sound = "wing", Go = function(u: number, S: any): (Vector3, CFrame, number)
	local p = Kit.out(u, 0, 0.74, 1.8)
	local at = if S.Here then bezier(V(0, 0, -S.Back), V(-16 * S.Side, 46, -S.Back - 8), Vector3.zero, p) else bezier(V(46 * S.Side, 58, -44), V(30 * S.Side, 6, -16), Vector3.zero, p)
	if S.Here then
		return at, turn(16 * sin(2 * math.pi * p), 0, 16 * S.Side * sin(math.pi * p)), 0
	end
	return at, turn(-16 * (1 - p) + 20 * sin(math.pi * Kit.seg(u, 0.4, 0.9)), -34 * S.Side * (1 - p), 26 * S.Side * sin(math.pi * p)), 0
end }
WAYS.pass = { Hits = { { 0.62, 0.7 } }, Air = 2, Over = true, Sound = "wing", Go = function(u: number, S: any): (Vector3, CFrame, number)
	local p = Kit.into(u, 0.02, 0.98, 1.7) -- at us and away over our heads
	local far = LENS.Z - S.Near.Z
	return V(0, S.Lift + (S.Clear - S.Lift) * Kit.smooth(p, 0.08, 0.5), -S.Back + (far + S.Back + S.Long) * p), turn(-4, 0, 9 * S.Side * sin(math.pi * p)), 0
end }
WAYS.ring = { Hits = { { 0.72, 0.6 } }, Air = 2, Sound = "wing", Go = function(u: number, S: any): (Vector3, CFrame, number)
	local p = Kit.smooth(u, -0.15, 0.86)
	if S.Here then
		return bezier(V(0, S.Lift, -S.Back), V(-34 * S.Side, S.Lift + 24, -S.Back + 4), V(0, S.Lift, 0), p), turn(0, 30 * S.Side * sin(2 * math.pi * p), 18 * S.Side * sin(math.pi * p)), 0
	end
	local a = 150 * (1 - p)
	local yaw = if a > 90 then a - 90 else -40 * sin(math.pi * a / 90) -- it looks where it swims, and at the end at us
	return V(26 * S.Side * sin(rad(a)), S.Lift + 24 * (1 - p), -26 + 26 * cos(rad(a))), turn(-14 * (1 - p), yaw * S.Side, 20 * S.Side * sin(math.pi * p)), 0
end }
WAYS.weave = { Hits = { { 0.82, 0.8 } }, Sound = "slide", Go = function(u: number, S: any): (Vector3, CFrame, number)
	local p = Kit.smooth(u, -0.1, 0.88)
	local s = 7.4 * (p - 1)
	return V((if S.Here then 5 else 11) * S.Side * sin(s) * (1 - p) ^ 0.6, 0, -S.Back * (1 - p)), turn(4 * sin(s * 2), 16 * S.Side * cos(s) * (1 - p), 7 * sin(s) * (1 - p)), S.Back * p
end }
WAYS.rise = { Hits = { { 0.06, 1 }, { 0.62, 0.8 } }, Sound = "slide", Go = function(u: number, S: any): (Vector3, CFrame, number)
	local p = Kit.back(u, 0.04, 0.66, 1.1)
	if S.Here then -- it ducks and shoots up right before us
		local down = sin(math.pi * Kit.smooth(u, 0, 0.62))
		return V(0, -0.45 * S.High * down, -S.Back * (1 - Kit.smooth(u, 0.1, 0.6))), turn(-10 * down + 12 * sin(math.pi * Kit.seg(u, 0.5, 0.95)), 0, 6 * S.Side * sin(5 * u)), 0
	end
	return V(0, -0.95 * S.High * (1 - p), -5 * (1 - p)), turn(26 * (1 - p), 0, 6 * S.Side * sin(5 * u)), 0
end }
local KINDS = { walk = { "stride", "drop" }, fly = { "swoop", "pass" }, swim = { "ring", "pass" }, slide = { "rise", "weave" } }

-- what it is, measured --------------------------------------------------------------------------------------------------------

local CORNERS: { Vector3 } = {}
for i = 0, 7 do
	CORNERS[i + 1] = V(if i % 2 == 0 then 0.5 else -0.5, if i % 4 < 2 then 0.5 else -0.5, if i < 4 then 0.5 else -0.5)
end

-- in its own space turned to the lens (its front +Z, the ground 0): the corners of its parts, the wings' and fins' apart, the middle of its eyes, half its head's height and width
local function measure(pet: Model, across: number): any
	local home = pet:GetPivot() * ANG(0, math.pi, 0) * ANG(0, -rad(across), 0)
	local body, wings = {}, {}
	local eyes, n = Vector3.zero, 0
	local head: BasePart? = nil
	local broad = 1
	for _, d in pet:GetDescendants() do
		if d:IsA("BasePart") and d.Transparency < 1 and d:GetAttribute("Kind") ~= "lid" then
			local at = home:ToObjectSpace(d.CFrame)
			local list = if string.find(d.Name, "^Wing") or string.find(d.Name, "^Case") or string.find(d.Name, "^Fin") then wings else body
			for _, c in CORNERS do
				table.insert(list, at * (d.Size * c))
				if d.Name == "Head" or string.find(d.Name, "^Eye") then
					broad = math.max(broad, math.abs((at * (d.Size * c)).X))
				end
			end
			if string.find(d.Name, "^Eye") and not string.find(d.Name, "Glow$") then
				eyes, n = eyes + at.Position, n + 1
			elseif d.Name == "Head" then
				head = d
			end
		end
	end
	head = head or pet:FindFirstChild("Body") :: BasePart? or pet.PrimaryPart
	local mid = if head then home:PointToObjectSpace(head.Position) else V(0, 3, 0)
	local front, back, high = -1e6, 1e6, 0
	for _, p in body do
		front, back, high = math.max(front, p.Z), math.min(back, p.Z), math.max(high, p.Y)
	end
	return { Body = body, Wings = wings, Eye = if n > 0 then eyes / n else mid, Head = if head then 0.5 * head.Size.Y else 1, Broad = broad, Front = front, Back = back, High = high }
end

-- how far up the lens has to look (radians) so that the highest of `points` stands `top` down the picture; h = the tangent of half its view
local function tilt(points: { Vector3 }, k: number, base: Vector3, from: Vector3, top: number, h: number): (number, number)
	local most = -1.5
	for _, p in points do
		local at = base + p * k - from
		if at.Z < -1 then
			most = math.max(most, atan2(at.Y, -at.Z))
		end
	end
	return most - atan((0.5 - top) * 2 * h), most
end

local function half(mm: number): number
	return 12 / mm
end

-- the largest it can be in the hero picture: its crown at the top line, its face over the card, its body beside the number, its wings a little over the
-- edges. Returns how many times its size, how far up he looks (radians), how high its feet stand
local MM = 20
local function fit(m: any, top: number, face: number): (number, number, number)
	local screen = (Workspace.CurrentCamera :: Camera).ViewportSize
	local h = half(MM)
	local wide = h * screen.X / math.max(screen.Y, 1)
	local function try(k: number): (number?, number)
		local base = V(0, 0, LENS.Z - FRONT - m.Front * k)
		local function crown(y: number): number
			return (select(2, tilt(m.Body, k, base + V(0, y, 0), LENS, top, h)))
		end
		local up, y = tilt(m.Body, k, base, LENS, top, h), 0
		local function down(angle: number): number -- where something at that angle is in the picture
			return 0.5 - math.tan(angle - up) / 2 / h
		end
		local function eyes(high: number): number
			local at = base + m.Eye * k - LENS
			return down(atan2(at.Y + high, -at.Z))
		end
		if up > rad(STEEP) or (m.Front - m.Back) * k > 84 then
			return nil, 0
		end
		up = math.max(up, rad(FLAT))
		while y < 60 and (down(crown(y)) > top + 0.005 or eyes(y) > face) and down(crown(y)) > 0.03 do
			y += 0.4
		end
		if eyes(y) > face + 0.015 then
			return nil, 0
		end
		for i, list in { m.Body, m.Wings } do
			for _, p in list do
				local at = base + p * k + V(0, y, 0) - LENS
				local deep = -at.Z * cos(up) + at.Y * sin(up)
				if deep > 1 and math.abs(at.X) / deep / wide > (if i == 1 then 0.78 else 1.06) then
					return nil, 0
				end
			end
		end
		return up, y
	end
	local lo, hi, pitch, lift = 1, 14, rad(FLAT), 0
	for _ = 1, 14 do
		local k = (lo + hi) / 2
		local up, y = try(k)
		if up then
			lo, pitch, lift = k, up, y
		else
			hi = k
		end
	end
	return lo, pitch, lift
end

-- the giant -------------------------------------------------------------------------------------------------------------------

function M.New(env: any, set: any, PLAN: any, o: any): any
	local L: any = { On = false, Shine = 0, Lift = 0, Goes = 0 }
	local shots, AT, LEN = o.Shots, PLAN.At, PLAN.Len
	local beatOf: { [string]: string } = {}
	for beat, shot in shots do
		beatOf[shot] = beat
	end
	local id = env.SpeciesId
	local m = measure(env.Pet, 0)
	local top = if env.Tier > 6 then 0.13 else TOP
	local face = if env.Phone then FACE_PHONE else FACE
	local side = if env.Take.N // 2 % 2 == 0 then 1 else -1
	local across = (ASIDE[id] or 0) * side
	local stands = if across ~= 0 then measure(env.Pet, across) else m -- as it stands before us
	local k, heroUp, lift = fit(stands, top, face)
	local gentle = has(GENTLE, id)
	local calm = env.Calm

	local legs, wings = env.Pet:FindFirstChild("LegL") or env.Pet:FindFirstChild("LegFL"), env.Pet:FindFirstChild("WingL")
	local kind = if has(SLITHERS, id) then "slide" elseif wings and env.Pet:GetAttribute("Flying") == true then "fly" elseif legs then "walk" else "swim"
	local N = env.Take.N
	local ways = KINDS[kind]
	local way = WAYS[ways[N % 2 + 1]]
	L.Kind, L.Way, L.K, L.Side, L.Gentle = kind, ways[N % 2 + 1], k, side, gentle

	local giant: Model? = env.Twin(k)
	if not giant then
		warn("[LookUp] no giant for " .. id)
	end
	local eye, high = m.Eye * k, m.High * k
	local floats = kind == "swim" or kind == "fly"
	local S = { Side = side, High = high, Lift = if kind == "swim" then 5 else 0, Clear = LENS.Y + 5 + 0.12 * high, Long = (m.Front - m.Back) * k + 14, Near = Vector3.zero, Here = shots.birth ~= nil, Back = 14 }
	-- its places: where the hero picture has it, near (it has come), far (it is only a shape)
	local HERO = V(0, lift, LENS.Z - FRONT - stands.Front * k)
	local NEAR = V(0, 0, HERO.Z + 5)
	local FAR = V(0, 0, HERO.Z - 7)
	S.Near = NEAR
	L.High, L.Mid, L.Far = high, FAR + V(0, S.Lift + 0.5 * high, 0), FAR -- (Far, Mid = where the dark shape stands, and its middle)

	-- its eyes in the dark
	local eyes: { any } = {}
	for _, d in if giant then giant:GetChildren() else {} do
		if d:IsA("BasePart") and string.find(d.Name, "^Eye.*Glow$") then
			local color = d.Color
			local _, _, bright = color:ToHSV()
			color = if bright < 0.35 then env.Color else color
			local list, guis = {}, {}
			for i, q in { { 1.5, 0.5, 0 }, { 0.6, 0.9, 0.5 } } do -- a wide soft light and a small hot one
				list[i] = Kit.Shine.Halo(d, { Color = color:Lerp(WHITE, q[3]), Size = q[1] * m.Head * k, Alpha = q[2] })
				list[i].Show(0)
			end
			for _, g in d:GetChildren() do
				if g:IsA("BillboardGui") then
					g.Brightness = 2
					table.insert(guis, g)
				end
			end
			table.insert(eyes, { p = d, own = d.Color, halos = list, guis = guis })
		end
	end
	local rim: Color3 = o.Rim or env.Color
	local line = Instance.new("Highlight") -- in the dark a line of light runs round it
	line.FillTransparency, line.OutlineColor, line.OutlineTransparency, line.DepthMode, line.Enabled = 1, rim, 0.25, Enum.HighlightDepthMode.Occluded, false
	line.Adornee, line.Parent = giant, giant
	local back = { Hero.Glow(set, T.glow, rim, 2.6), Hero.Glow(set, T.flare, rim:Lerp(WHITE, 0.4), 3) }
	local warm = Color3.fromRGB(255, 220, 170)
	local keyColor = if gentle then (o.Key or WHITE):Lerp(warm, 0.5) else o.Key or WHITE
	local close = set:Lamp(60, keyColor, 0) -- the lamp on its face when it bends to us: it stands still there and burns from the first of these shots on (the engine's grid of
	-- light follows a lamp that has just come, or that moves, only a second later, and by chance a face stayed black)
	local key, under, edges = set:Lamp(60, keyColor, 0), set:Lamp(60, (o.Under or env.Color):Lerp(WHITE, 0.2), 0), { set:Lamp(60, rim:Lerp(WHITE, 0.25), 0), set:Lamp(60, rim:Lerp(WHITE, 0.5), 0) } -- (few and weak: strong ones painted every creature in their colour)

	-- what lies between it and us
	local deep: Color3 = o.Deep or env.Color:Lerp(Color3.new(), 0.72)
	local haze = deep:Lerp(rim, 0.18)
	local hold = set:Part("LookAir", Vector3.one, CFrame.identity, { Transparency = 1 })
	local w0 = { Hold = hold, Calm = calm, Space = env.Space, Emitter = function(_cf: CFrame, size: Vector3, spec: any): ParticleEmitter
		spec.shape, spec.style = Enum.ParticleEmitterShape.Box, Enum.ParticleEmitterShapeStyle.Volume
		spec.rate *= FXKit.DeviceScale
		local e = FXKit.emitter(set:Part("LookNear", size, nil, { Transparency = 1 }), spec)
		e.Enabled = false
		return e
	end }
	local mist = { Air.Mist(w0, { High = 70, Color = haze, Speed = 0.03, Glow = 0.15 }), Air.Mist(w0, { High = 24, Color = haze, Speed = -0.05, Glow = 0.15 }), Air.Mist(w0, { High = 11, Color = haze:Lerp(rim, 0.2), Speed = 0.08, Glow = 0.2, Tex = "vfx_fog" }) }
	local rays = {}
	for i = 1, if env.Phone then 2 else 4 do
		rays[i] = Air.Shafts(w0, { Color = rim:Lerp(WHITE, 0.15), W0 = 8, W1 = 54 })
	end
	local near = Air.Near(w0, { Wind = V(-14 * side, 5, 0), Color = rim, Streaks = 0, Blobs = 7 })
	local stroke = if gentle or env.Tier < 6 then nil else Air.Strike(w0, { Color = rim:Lerp(WHITE, 0.4), Wide = 0.8 })
	FXKit.load({ FXKit.tex("vfx_mist") or "", FXKit.tex("vfx_fog") or "", FXKit.tex("vfx_shafts") or "", FXKit.tex("vfx_blur_fb") or "", FXKit.tex("vfx_strike_a") or "", FXKit.tex("vfx_strike_c") or "" })

	-- the light: what the world asks for (env.Light) goes on, but in these pictures it comes through this
	local night: number = o.Night or 1
	local world: { [string]: any } = {} -- the light it asked for last
	local ask = env.Light
	local mood = "own" -- own = the world's, deep = the shade, full = the hero picture
	local before: any = nil
	local BLACK = Color3.new()
	local function mixed(): { [string]: any }
		local v = table.clone(world)
		local amb, out = v.Ambient or Lighting.Ambient, v.OutdoorAmbient or Lighting.OutdoorAmbient
		if mood == "deep" then
			v.ClockTime, v.Brightness = 12.9, 5 -- low behind it: it draws the edges
			v.ExposureCompensation = (v.ExposureCompensation or 0) - 1.45 * night
			local grey = 0.3 * deep.R + 0.59 * deep.G + 0.11 * deep.B
			local dusk = deep:Lerp(Color3.new(grey, grey, grey), 0.45) -- (in the full colour every creature would be of that colour too)
			local shade = math.min((if L.Near then 0.55 else 0.8) * night, 1) -- (close before us its face has to be read, whatever its lamp does)
			v.Ambient, v.OutdoorAmbient = amb:Lerp(dusk:Lerp(BLACK, 0.2), shade), out:Lerp(dusk, shade)
			v.AtmosphereDensity = math.max(v.AtmosphereDensity or 0, (o.Haze or 0.3) * night)
			v.AtmosphereColor, v.AtmosphereDecay = (v.AtmosphereColor or haze):Lerp(haze, 0.8), deep
			v.Haze = 0
		elseif mood == "full" then
			v.ClockTime, v.Brightness = if side > 0 then 9.4 else 14.6, math.clamp(1.7 * (v.Brightness or 1), 1.6, 3) -- from one side: that one is bright, the other in the shade
			v.Ambient, v.OutdoorAmbient = amb:Lerp(BLACK, 0.4), out:Lerp(BLACK, 0.4)
		end
		return v
	end
	env.Light = function(values: { [string]: any }, seconds: number)
		for key_, v in values do
			world[key_] = v
		end
		ask(mixed(), seconds)
	end
	local casts: { BasePart } = {} -- a giant lies in every ring of the sun's shadow and is drawn once more for each: in the shade it throws none
	for _, d in if giant then giant:GetDescendants() else {} do
		if d:IsA("BasePart") and d.CastShadow then
			table.insert(casts, d)
		end
	end
	local grade: ColorCorrectionEffect? = nil
	local function light(to: string, seconds: number)
		if mood == to then
			return
		end
		if mood == "own" then
			before = { lat = Lighting.GeographicLatitude, air = Lighting.EnvironmentDiffuseScale }
			for _, name in { "ClockTime", "Brightness", "Ambient", "OutdoorAmbient", "ExposureCompensation" } do -- what the world never named has to come back as well
				world[name] = if world[name] == nil then (Lighting :: any)[name] else world[name]
			end
			local sky = Lighting:FindFirstChildOfClass("Atmosphere")
			for name, prop in { AtmosphereDensity = "Density", AtmosphereColor = "Color", AtmosphereDecay = "Decay", Haze = "Haze" } do
				world[name] = if world[name] == nil and sky then (sky :: any)[prop] else world[name]
			end
			local g = Instance.new("ColorCorrectionEffect")
			g.Name, g.Parent = "LookUpGrade", Lighting
			grade = g
		end
		mood = to
		for _, d in casts do
			d.CastShadow = to ~= "deep"
		end
		if to == "own" then
			Lighting.GeographicLatitude, Lighting.EnvironmentDiffuseScale = before.lat, before.air
			if grade then
				grade:Destroy()
				grade = nil
			end
			for i, m_ in mist do
				m_.Show(0)
			end
			for _, r in rays do
				r.Show(0)
			end
			near(false)
			if stroke then
				stroke.Play(0, 100, Vector3.zero, Vector3.yAxis)
			end
		else
			Lighting.GeographicLatitude, Lighting.EnvironmentDiffuseScale = if to == "deep" then -46 else 40, if to == "deep" then 0.12 else 0.4
			local g = grade :: ColorCorrectionEffect
			g.TintColor, g.Contrast, g.Saturation = WHITE:Lerp(rim, if to == "deep" then 0.14 else 0.04), if to == "deep" then 0.16 else 0.08, 0.06
		end
		ask(mixed(), seconds)
	end
	function L.Off()
		light("own", 0)
	end
	env.LookUp = L

	local dust, wind = o.Dust or FXKit.cs(Color3.fromRGB(196, 178, 160), Color3.fromRGB(120, 104, 96)), o.Wind or FXKit.cs(WHITE)
	set:Burst("LookDust", { -- what its feet throw up, away to both sides: never over its face
		{ n = 7, spec = { tex = T.smoke, book = "once", life = NumberRange.new(0.6, 1), size = FXKit.seq({ 4, 9, 11 }), alpha = FXKit.fade(0.1, 0.05, 0.3), speed = NumberRange.new(22, 46), drag = 2.4, spread = Vector2.new(84, 84), color = dust, light = 0, influence = 1 } },
		{ n = 16, spec = { tex = T.bubble, life = NumberRange.new(0.7, 1.3), size = FXKit.seq({ 1.5, 1.2, 0 }), alpha = FXKit.fade(0, 0.02, 0.2), speed = NumberRange.new(26, 62), drag = 0.8, accel = V(0, -70, 0), spread = Vector2.new(58, 58), color = dust, light = 0, influence = 1 } },
	})
	set:Burst("LookWind", { -- what goes past the lens
		{ n = 20, spec = { tex = T.line or T.streak, life = NumberRange.new(0.3, 0.5), size = FXKit.seq({ 0.6, 3.6, 2 }), alpha = FXKit.fade(0.45, 0.15, 0.5), speed = NumberRange.new(90, 170), dir = Enum.NormalId.Back, spread = Vector2.new(38, 38),
			orient = Enum.ParticleOrientation.VelocityParallel, color = wind, brightness = 1.6 } },
	})

	-- the lens, set space. th = how far up it looks, yaw = to the right; the shots read them through Cam, Look, Mm and Roll
	local cam = { At = LENS, Up = heroUp, Yaw = 0, Mm = { MM, MM }, Roll = { 0, 0 } }
	local hits: { { number } } = {} -- { second, how hard }: what makes him flinch
	local follow: number? = nil
	local screenWide = (Workspace.CurrentCamera :: Camera).ViewportSize
	local aspect = screenWide.X / math.max(screenWide.Y, 1)
	local function aside(share: number, mm: number): number -- the lens turns so far that what is straight before it stands there in the picture
		return atan((0.5 - share) * 2 * half(mm) * aspect)
	end
	local function look(at: Vector3, up: number, yaw: number, mm: number, roll: number?)
		cam.At, cam.Up, cam.Yaw = at, up, yaw
		cam.Mm[1], cam.Mm[2] = mm, mm
		local r = if calm then 0 else roll or 0
		cam.Roll[1], cam.Roll[2] = r, r
	end
	local function aim(at: Vector3?)
		env.PetLook(if across ~= 0 then nil else at, giant)
	end
	local function place(q: Model?, cf: CFrame)
		cf *= ANG(0, rad(across), 0)
		L.At = cf.Position
		if q then
			L.Base = CFrame.new(cf.Position) * ANG(0, math.pi, 0) * cf.Rotation -- (its own front is -Z)
			env.PetAt(L.Base, q)
			PetVisualController.KeepRevealYaw(q)
		end
	end
	local now = "none"
	local function show(which: string) -- giant, wait (under the plain, on its way into memory) or none
		if now == which then
			return
		end
		now = which
		env.PetShow(which ~= "none", giant)
		if which ~= "giant" then
			env.PetAt(BELOW, giant)
		end
	end

	-- the beats: (t = seconds in it, n = its length, w)
	local BEAT: { [string]: (number, number, number) -> () } = {}
	local out = o.Out or 0
	local air: boolean? = nil
	local function flies(on: boolean)
		if air ~= on and giant then
			air = on
			env.PetAir(on, giant)
		end
	end
	local function lids(open: number, shine: number) -- how far its eyes are lit, and how much light stands round them (only in the dark: it would lie over the face)
		if open == L.Open and shine == L.Shine then
			return
		end
		L.Open, L.Shine = open, shine
		line.Enabled = shine > 0
		for i, e in eyes do -- one after the other
			local u = math.clamp(open * 1.25 - 0.25 * (i - 1) / math.max(#eyes - 1, 1), 0, 1)
			e.p.Color = BLACK:Lerp(e.own, u)
			for _, halo in e.halos do
				halo.Show(u * shine)
			end
		end
	end
	-- the light behind it, the lamps on its edges and under it, mist and rays: `dark` = how much of the shade is on (0..1), face = the lamp on its face, foot = where it stands
	local wide = 0
	for _, p in m.Body do
		wide = math.max(wide, math.abs(p.X) * k)
	end
	local front = m.Front * k
	local function air_(foot: Vector3, dark: number, face: number)
		if L.Shine > 0 then
			local lens = env.At(cam.At)
			for _, e in eyes do
				local to = lens - e.p.Position
				for _, g in e.guis do
					g.StudsOffsetWorldSpace = to.Unit * math.min(1.6 * m.Head * k + 2, 0.4 * to.Magnitude) -- before brow and beak, on the way to our eyes
				end
			end
		end
		local behind = foot.Z + m.Back * k
		for i, g in back do
			Hero.Shine(set, g, V(foot.X, foot.Y + 0.66 * high, behind - 24), (if i == 1 then 2.7 else 1.5) * high, 1 - (if i == 1 then 0.55 else 0.4) * (0.25 + 0.75 * dark))
		end
		for i, l in edges do
			local s = if i == 1 then side else -side
			l.Light.Brightness = (if i == 1 then 2.4 else 1.2) * (0.3 + 0.7 * dark)
			set:Put(l, CF(foot.X + s * (wide + 9), foot.Y + (if i == 1 then 0.85 else 0.6) * high, foot.Z + 0.3 * m.Back * k - 6))
		end
		under.Light.Brightness = (0.05 + 0.5 * math.min(face, 1)) * dark
		set:Put(under, CF(foot.X + 5 * side, math.max(foot.Y, 0) + 3, foot.Z + front + 7))
		key.Light.Brightness = if L.Near then 0 else face * (o.Bright or 1) * (0.25 + 0.65 * dark)
		-- (no further to the side for a wide one: the lamp reaches 60 studs, and a fan of tails that stood open when it was measured left the face black)
		set:Put(key, CF(foot.X - (math.min(wide, 10) + 16) * side, foot.Y + 0.8 * high, foot.Z + front + 12))
		mist[1].At(V(-170, 12, behind - 14), V(170, 18, behind - 14), 6)
		mist[2].At(V(-110, 3, foot.Z + front + 5), V(110, 5, foot.Z + front + 5), 1)
		mist[1].Show(0.4 * dark)
		mist[2].Show(0.75 * dark)
		local from = V(foot.X, foot.Y + 1.05 * high, behind - 16)
		for i, r in rays do -- they fan out past it to both sides, never straight at the lens
			local a = ({ -1, 1, -0.55, 0.55 })[i]
			r.At(from + V(4 * a, 0, 0), V(foot.X + a * (wide + 62), if i > 2 then 6 else 0.7 * high, foot.Z + front + 8))
			r.Show((if calm then 0.6 else 0.6 + 0.2 * sin(0.9 * L.T + 1.7 * i)) * dark)
		end
		near(dark > 0.3)
	end
	-- close before the lens, along the lower edge of the picture
	local function veil(up: number, much: number)
		local at = cam.At + V(0, sin(up - 0.44), -cos(up - 0.44)) * 13
		mist[3].At(at + V(-26, -1, 0), at + V(26, 1, 0), 0)
		mist[3].Show(much)
	end

	local hidden = false -- (birth, while the little cloud is still there)
	function BEAT.shade(t: number, n: number)
		show(if hidden then "wait" else "giant")
		light("deep", 0)
		flies(floats)
		lids(Kit.smooth(t, 0.26 * n, 0.26 * n + 0.2), 1)
		local up = if calm then 1 else Kit.out(t, -0.1, 0.8 * n, 2)
		local bob = if floats and not calm then 1.6 * sin(1.7 * t) else 0
		local at = FAR + (if o.Above then V(0, S.Lift + 1.6 * high * (1 - up) + bob, 0) elseif floats then V(0, S.Lift + 9 * (1 - up) + bob, 0) else V(0, -0.36 * high * (1 - up), 0))
		L.At = at
		if not hidden then
			place(giant, CF(at) * turn(-7 * up, 0, if calm then 0 else 1.5 * sin(1.1 * t)))
			aim(LENS)
		end
		local from = LENS + V(-4 * side, -2.4, 0)
		look(from, (tilt(m.Body, k, FAR + V(0, S.Lift, 0), from, top - 0.04, half(19))), -atan(from.X / (from.Z - FAR.Z)) * 0.5, 19)
		air_(if hidden then FAR else at * V(1, 0, 1), 1, 0)
		veil(cam.Up, 0.45)
		if stroke then -- it stands before a stroke of light as its eyes open
			stroke.Play(L.T, L.Began + 0.2 * n + (o.Out or 0), V(34 * side, 190, FAR.Z - 130), V(26 * side, 6, FAR.Z - 120))
		end
	end

	function BEAT.loom(t: number, n: number)
		show("giant")
		light("deep", 0)
		flies(floats)
		lids(1, 1)
		local bob = if calm then 0 else 1.6 * sin(1.7 * t)
		place(giant, CF(FAR + V(0, S.Lift + (if floats or o.Above then bob else 0), 0)) * turn(-7 + 0.6 * bob))
		aim(LENS)
		local from = LENS + V(-3 * side, -3, 3 * (if calm then 0 else t / n))
		look(from, tilt(m.Body, k, FAR + V(0, S.Lift, 0), from, 0.17, half(17)), 0, 17, 2 * side)
		air_(FAR, 1, 0)
		veil(cam.Up, 0.35)
	end

	function BEAT.come(t: number, n: number)
		show("giant")
		light("deep", 0)
		lids(1, 0.05 * math.floor(20 * (1 - Kit.smooth(t, 0, 0.7 * n))))
		local u = math.clamp(t / n, 0, 1)
		if calm then -- it stands there and only comes a little nearer
			u = 1
		end
		local off, body, far = way.Go(u, S)
		local over = way.Over and not calm
		if calm then
			off, body, far = V(0, S.Lift, -5 * (1 - Kit.smooth(t, 0, n))), CFrame.identity, 0
		end
		flies(kind == "swim" or not calm and u < (way.Air or 0))
		place(giant, CF(NEAR + off) * body)
		if giant then
			PetVisualController.SetRevealGait(giant, far, not calm and far > 0 and u < 0.86)
		end
		aim(if over and u > 0.35 then nil else LENS)
		local from = LENS + V(-4 * side, -2.6, 0)
		local want = tilt(m.Body, k, NEAR + off, from, top - 0.07, half(18))
		want = math.clamp(want, rad(6), rad(if over then 66 else 46))
		follow = if follow and not calm then follow + (want - follow) * (1 - exp(-L.dt * 9)) else want
		local x = math.clamp((NEAR + off).X - from.X, -40, 40)
		look(from, follow :: number, 0.55 * atan(x / math.max(from.Z - (NEAR + off).Z, 14)), 18, -3 * side * sin(math.pi * u))
		air_(if over then FAR else NEAR, 1, 0.7 * math.min(u * 3, 1))
		veil(cam.Up, 0.3) -- (the lamps stand where it comes to: ones that move with it light it a second late)
	end

	function BEAT.birth(t: number, n: number, w: number)
		if t < o.Snap then
			hidden = t < out
			BEAT.shade(math.max(t - out, 0), o.Snap - out, w)
			follow = nil
		else
			BEAT.come(t - o.Snap, n - o.Snap, w)
		end
	end

	-- the paw it sets down beside us: one of its own front legs once more, from its foot up (which stands a little over the lower edge of the picture); for one without legs the stones it has thrown up
	local paw: { any }, planted, broad = {}, 0.24, 0
	local stones = {}
	if giant then
		local s = if side > 0 then "L" else "R"
		for _, names in { { "LegF" .. s, "ShinF" .. s }, { "Leg" .. s, "Shin" .. s } } do
			local home = giant:GetPivot() * ANG(0, math.pi, 0)
			local lo, hi = V(1e6, 1e6, 1e6), V(-1e6, -1e6, -1e6)
			for _, d in giant:GetChildren() do
				if #paw < 6 and d:IsA("BasePart") and (d.Name == names[1] or d.Name == names[2] or d.Name == names[1] .. "Glow" or d.Name == names[2] .. "Glow") then
					local c = d:Clone()
					for _, x in c:GetDescendants() do
						if not (x:IsA("SurfaceAppearance") or x:IsA("Decal")) then
							x:Destroy()
						end
					end
					c.Anchored, c.CanCollide, c.CanQuery, c.CanTouch = true, false, false, false
					local at = home:ToObjectSpace(d.CFrame)
					for _, q in CORNERS do
						local p = at * (d.Size * q)
						lo, hi = lo:Min(p), hi:Max(p)
					end
					table.insert(paw, { Part = c, At = at })
				end
			end
			if #paw > 0 then
				local foot = V((lo.X + hi.X) / 2, lo.Y, (lo.Z + hi.Z) / 2)
				broad = (hi.X - lo.X) / 2
				for _, q in paw do
					q.At -= foot
					q.Part.CFrame = env.AtCF(BELOW)
					q.Part.Parent = set.Folder
				end
				break
			end
		end
	end
	if #paw == 0 then
		for i = 1, 5 do
			local d = set:Part("LookStone", V(1, 0.8, 1.1) * (0.7 + 0.5 * Kit.rnd(i, 3)), nil, { Color = deep:Lerp(WHITE, 0.12) })
			stones[i] = { Part = d, Pivot = Vector3.zero, Hidden = true }
		end
	end
	local function beside(t: number, n: number, on: boolean)
		local edge = 15 * half(24) * aspect -- of the picture, where the paw stands: it takes the outer third of that side and leaves the face free
		local x = math.max(0.86 * edge, 0.68 * edge + broad) * side
		local down = if calm then 1 else Kit.into(t, 0, planted * n, 2)
		if on or L.Paw then
			for _, q in paw do
				set:Move(q.Part, env.AtCF(if on then CF(x, LENS.Y + (if env.Tier > 6 then 3 else 2.3) + 24 * (1 - down), LENS.Z - 15) * q.At else BELOW))
			end
			for i, q in stones do
				if on then
					local a = 0.5 * t + i
					local far = 9 + i
					set:Put(q, CF(far * half(24) * aspect * (0.74 + 0.05 * i) * (if i % 2 == 0 then side else -side), LENS.Y + far * (0.1 + 0.17 * i) - 1.4 * t, LENS.Z - far) * ANG(a, 0.7 * a, 0.4 * a))
				else
					set:Hide(q)
				end
			end
		end
		L.Paw = on
	end

	-- its eyes stand before ours: the body hangs from them, its feet are below the picture
	local reach = (m.Front - m.Eye.Z) * k
	local seen: { BasePart } = {}
	for _, d in if giant then giant:GetChildren() else {} do
		if d:IsA("BasePart") and string.find(d.Name, "^Eye") then
			table.insert(seen, d)
		end
	end
	local function gaze(): Vector3 -- where its eyes are, as it was drawn last
		local are = Vector3.zero
		for _, d in seen do
			are += env.Space:PointToObjectSpace(d.Position) / #seen
		end
		return are
	end
	-- one whose move takes it up and away is held in the picture: how far down it has to come so that its eyes are under the top edge
	local function held(up: number, mm: number): number
		if #seen == 0 or L.dt <= 0 then
			return L.Held or 0
		end
		local at = gaze() - cam.At
		local over = at.Y - math.tan(up + atan((0.5 - top - 0.05) * 2 * half(mm))) * -at.Z
		L.Held = math.clamp((L.Held or 0) - over * (1 - exp(-L.dt * 12)), -1.2 * high, 0)
		return L.Held
	end
	local wanted: Vector3?, slip = nil, Vector3.zero -- a long neck takes its head elsewhere as it looks down: the body makes up for it
	-- the head takes 0.6 of the picture's height, a broad one half its width, and its snout stays 8 studs away
	local dist = (if across ~= 0 then 1.25 elseif id == "HollyCardinal" then 1.35 else 1) * math.max(2 * m.Head * k / (0.6 * 2 * half(24)), 2 * m.Broad * k / (0.5 * 2 * half(24) * math.min(aspect, 1.78)), reach + 8) -- (the Cardinal's open wings reach far before its face)
	local el, az = rad(27), rad(-5 * side)
	local bends = LENS + V(sin(az) * cos(el), sin(el), -cos(az) * cos(el)) * dist
	function BEAT.bend(t: number, n: number)
		show("giant")
		light("deep", 0)
		if not L.Near then
			L.Near = true
			ask(mixed(), 0.2)
		end
		lids(1, 0)
		flies(floats)
		local mm = 24
		local down = if calm then 1 else Kit.back(t, 0.08 * n, 0.6 * n, 0.7)
		local at = bends
		local off
		if N % 3 == 1 then -- in from the side, the other one than its paw
			off = V(-1.7 * side * dist * (1 - down), 0.16 * dist * (1 - down), -0.2 * dist * (1 - down))
		elseif floats then -- from above
			off = V(0, 0.95 * dist * (1 - down), -0.45 * dist * (1 - down))
		else -- from where it stands, feet on the ground, its head comes down to us (owner, 2027-01-01: "pets floating midair": the whole of it came down out of the air, legs and all)
			off = (NEAR + eye - bends) * (1 - down)
		end
		local near, sway = 0, if calm then 0 else sin(2.2 * t)
		if gentle then -- it comes nearer and rubs its nose on us
			near = 0.1 * dist * Kit.smooth(t, 0.5 * n, 0.85 * n) * math.clamp((dist - reach - 6) / (0.1 * dist), 0, 1)
			sway *= 2.4
		end
		at += off + V(0, 0, near)
		if t < 0.05 then
			wanted, slip, L.Nod = nil, Vector3.zero, 0
		elseif wanted and #seen > 0 then
			slip += (wanted - gaze()) * (1 - exp(-L.dt * 10))
		end
		wanted = at
		local head = giant and giant:FindFirstChild("Head") :: BasePart?
		if head and #seen > 0 and t >= 0.05 then -- its whole body leans until we look into its eyes (a head that turned by itself would come after it and go too far)
			local to = head.CFrame:PointToObjectSpace(env.At(LENS)) - head.CFrame:PointToObjectSpace(env.At(gaze()))
			local high_ = math.deg(atan2(to.Y, math.sqrt(to.X * to.X + to.Z * to.Z)))
			local best = FACE_AT[id] or 0
			L.Nod = math.clamp((L.Nod or 0) + (high_ - math.clamp(high_, best - 4, best + 4)) * (1 - exp(-L.dt * 9)), -35, 45)
			L.Face = high_
		end
		local nod: number = L.Nod or 0
		local more = (ASIDE_BEND[id] or 0) * side
		local body = turn(-15 * down + nod, more + if N % 3 == 1 then -26 * side * (1 - down) else 0, (if N % 3 == 1 then -12 * side * (1 - down) else 0) + 2.4 * sway)
		place(giant, CF((CF(at) * ANG(0, math.pi, 0) * body * ANG(0, rad(across), 0) * ANG(0, math.pi, 0) * CF(-eye)).Position + slip) * body)
		-- PetLook aims from 0.8 of its height; this close the line has to start at its eyes, or a low head looks down past us and its brows hide them
		aim(if more ~= 0 or head then nil elseif #seen > 0 then L.Base * V(0, 0.8 * high, 0) + LENS + V(0, 0.15 * dist, 0) - gaze() else LENS)
		local from = LENS + V(0, 0, if gentle or calm then 0 else 0.9 * Kit.smooth(t, 0.6 * n, 0.66 * n))
		look(from, el - rad(1.5), aside(0.5, mm) + az * 0.6, mm, 1.4 * side)
		beside(t, n, true)
		air_(at - V(0, 0.75 * high, eye.Z), 0.9, 1)
		veil(el, 0.65)
	end

	function BEAT.roar(t: number, n: number)
		show("giant")
		lids(1, 0)
		flies(floats)
		local at = 0.36 * n
		local wind, blow = 0, 0
		if not calm and not gentle then
			wind = Kit.smooth(t, 0, 0.8 * at) * (1 - Kit.smooth(t, 0.85 * at, at + 0.06))
			blow = Kit.smooth(t, 0.85 * at, at + 0.06) * (1 - 0.5 * Kit.smooth(t, at + 0.4, n))
		end
		local base = HERO + V(0, 0.03 * high * wind, 2 - 5 * wind + 4 * blow)
		if t < 0.05 then
			L.Held = 0
		end
		place(giant, CF(base + V(0, held(cam.Up, cam.Mm[1]), 0)) * turn(9 * wind - 7 * blow, 0, if gentle and not calm then 3 * sin(3 * t) else 0))
		aim(LENS)
		local from = LENS + V(5 * side, -2.4, -1)
		look(from, math.max((tilt(m.Body, k, HERO + V(0, 0, 2), from, top - 0.05, half(19))), rad(32)) + rad(2) * wind, 0.5 * atan(-from.X / (from.Z - HERO.Z)), 19 - 1.2 * blow, 3 * side)
		local up = Kit.smooth(t, at - 0.05, at + 0.3) -- the light comes up with it
		light(if t < at then "deep" else "full", if t < at then 0 else 0.3)
		air_(base, 1 - 0.75 * up, 0.9 + 0.3 * up)
		veil(cam.Up, 0.3 * (1 - up))
	end

	function BEAT.hero(t: number, n: number)
		show("giant")
		lids(1, 0)
		local up = if L.From == "roar" then 1 else Kit.smooth(t, 0.35, 0.8) -- (without a roar before it, it comes up here, with its move)
		light(if up > 0 then "full" else "deep", if L.From == "roar" then 0 else 0.35)
		flies(kind == "swim")
		local bob = if kind == "swim" and not calm then 1.2 * sin(1.5 * t) else 0
		L.Lift = if t < 0.05 then 0 else L.Lift or 0 -- (the first frame may come late)
		if t >= 0.05 and #seen > 0 then -- one that lowers its head to look at us is lifted until its face is clear of the card
			local at = gaze() - LENS
			local short = math.tan(heroUp + atan((0.5 - face + 0.02) * 2 * half(MM))) * -at.Z - at.Y
			L.Lift = math.clamp(L.Lift + short * (1 - exp(-L.dt * 4)), 0, 0.3 * high)
		end
		place(giant, CF(HERO + V(0, bob + L.Lift + held(heroUp, MM), 0)) * turn(-3))
		aim(LENS + V(0, 1, 0))
		local away = if calm then 0 else 3.4 * (1 - Kit.out(t, 0, math.max(n, 2), 2))
		look(LENS + V(0, 0, away), heroUp, aside(MIDDLE, MM), MM)
		air_(HERO, 1 - 0.8 * up, 1.1)
		veil(cam.Up, 0.3 * (1 - up))
	end

	-- the world's options get these pictures and what is heard and felt in them
	function L.Dress(opts: any)
		opts.LookUp = true
		local function point(): Vector3
			return env.At(cam.At)
		end
		local function ahead(): Vector3
			return env.At(cam.At + V(sin(cam.Yaw) * cos(cam.Up), sin(cam.Up), -cos(cam.Yaw) * cos(cam.Up)) * 30)
		end
		for beat, shot in shots do
			opts.Shots[shot] = { Cam = point, Look = ahead, Mm = cam.Mm, Roll = cam.Roll, Hand = if beat == "hero" then 0.12 else 0.3, Grade = opts.Shots[shot] and opts.Shots[shot].Grade }
		end
		local function cue(c: any)
			table.insert(opts.Cues, c)
		end
		local function hit(shot: string, at: number, hard: number, kindOf: string)
			local foot = V(0, 0.5, NEAR.Z + 0.5 * m.Front * k)
			cue({ shot, at, Loose = true, Shake = { 1.7 * hard, 0.35 + 0.15 * hard }, Do = function()
				table.insert(hits, { AT[shot] + at, hard })
				if kindOf == "wing" then
					set:Fire("LookWind", CF(0, 12, NEAR.Z + 10), nil, 1)
				else
					set:FireAll("LookDust", { foot + V(-9, 0, 2), foot + V(10, 0, 0) }, nil, 0.8 + 0.3 * hard)
				end
			end })
			if kindOf == "wing" then
				cue({ shot, at - 0.1, Loose = true, Sfx = "WingFlapBig", Opts = { Volume = 0.6 } })
				cue({ shot, at - 0.05, Loose = true, Sfx = "WhooshBy", Opts = { Volume = 0.5 } })
			elseif kindOf == "slide" then
				cue({ shot, at, Loose = true, Sfx = "RockDebris", Opts = { Volume = 0.5 } })
			else
				cue({ shot, at, Loose = true, Sfx = "HitCrater", Opts = { Volume = math.min(0.35 + 0.25 * hard, 0.75), Pitch = 0.8 } })
			end
		end
		local function wakes(shot: string, n: number, from: number?)
			cue({ shot, (from or 0) + 0.26 * n, Loose = true, Sfx = if gentle then "SparkleRise" else "MonsterBreath", Opts = { Volume = if gentle then 0.4 else 0.35 } })
		end
		if shots.shade then
			wakes(shots.shade, LEN[shots.shade])
		end
		if shots.birth then
			wakes(shots.birth, o.Snap - out, out)
		end
		local come, from = shots.come or shots.birth, if shots.birth then o.Snap else 0
		if come then
			for _, h in way.Hits do
				hit(come, from + h[1] * (LEN[come] - from), h[2], way.Sound)
			end
		end
		if shots.bend then
			local n = LEN[shots.bend]
			cue({ shots.bend, 0, Loose = true, Sfx = "WhooshLow", Opts = { Volume = 0.5 }, Do = function()
				set:Clear() -- nothing of what flew before hangs between its face and ours
			end })
			if gentle then -- first it looks at us, then it rubs its nose on us
				cue({ shots.bend, 0.55 * n, Loose = true, Do = function()
					env.PetPose("nuzzle", 0.6, giant)
				end })
			end
			if #paw > 0 then
				cue({ shots.bend, planted * n, Loose = true, Sfx = "HitCrater", Opts = { Volume = 0.45, Pitch = 0.85 }, Shake = { 1.2, 0.35 }, Do = function()
					table.insert(hits, { AT[shots.bend] + planted * n, 0.7 })
				end })
			end
			if gentle then
				cue({ shots.bend, 0.55 * n, Loose = true, Sfx = "PetJoy", Opts = { Volume = 0.6 } })
			else
				cue({ shots.bend, 0.6 * n, Loose = true, Sfx = "MonsterBreath", Opts = { Volume = 0.45, Pitch = 1.1 }, Do = function() -- it blows at us
					table.insert(hits, { AT[shots.bend] + 0.6 * n, 0.55 })
					set:Fire("LookWind", CF(0, 10, LENS.Z - 20), nil, 0.7)
				end })
			end
		end
		if shots.roar then
			local n = LEN[shots.roar]
			cue({ shots.roar, 0, Do = function()
				env.PetPose("stand", 0.2, giant)
				env.PetMove(true, giant)
			end })
			cue({ shots.roar, 0.36 * n, Loose = true, Sfx = if gentle then "ChoirHit" else "HitBoom", Opts = { Volume = 0.55 }, Shake = if gentle then nil else { 2.2, 0.7 }, Do = function()
				if not gentle then
					table.insert(hits, { AT[shots.roar] + 0.36 * n, 1.2 })
					set:Fire("LookWind", CF(0, 0.6 * high, HERO.Z + m.Front * k), nil, 1.2)
				end
			end })
		end
		cue({ shots.hero, 0, Do = function()
			env.PetPose("stand", 0.2, giant)
			if shots.roar then
				env.PetMove(false, giant)
			end
		end })
		cue({ shots.hero, 0.3, Loose = true, Do = function() -- where there is no roar (or the short film left it out) its move is seen here
			if not shots.roar or env.Short and not PLAN.AtShort[shots.roar] then
				env.PetMove(true, giant)
			else
				env.PetPose("perk", 1.4, giant)
			end
		end })
		-- and then he sees how big it is
		cue({ "two", 0, Do = function()
			L.Step(1e9, "two", 0)
			env.PetMove(false, giant)
			env.PetShow(true)
			env.PetBlack(false)
			env.PetAir(false)
			env.PetAt(CFrame.lookAt(env.Marks.Pet, env.Marks.Pet + V(-0.35, 0, 1)))
			env.AvatarAt(CFrame.lookAt(env.Marks.Avatar, env.Marks.Avatar + V(1, 0, 0.7)))
			env.Cloud.Hide()
			env.After(0.5, function() -- (its size waited for this picture; where a number climbs, that number calls it)
				if not tonumber(env.Data.OneIn) then
					env.Card("Size")
				end
			end)
		end })
	end

	function L.Step(w: number, shot: string, dt: number)
		local beat = beatOf[shot]
		L.On, L.dt = beat ~= nil, dt
		env.Giant = beat ~= nil
		if not beat then
			follow = nil
			if L.Paw then
				beside(0, 1, false)
			end
			for _, l in { key, under, close, edges[1], edges[2] } do
				l.Light.Brightness = 0
			end
			L.Near = false
			light("own", 0)
			for _, g in back do
				Hero.Shine(set, g, Vector3.zero, 0, 1)
			end
			local first = AT[shots.birth or shots.shade or shots.come]
			if now == "giant" then -- it goes, and its shadow on the ground with it: that is only drawn away while its body is still there
				flies(true)
				show("wait")
				L.Goes = 3
			elseif (L.Goes or 0) > 0 then
				L.Goes -= 1
			else
				show(if w <= first and (env.Short or w > first - 1.6) then "wait" else "none")
			end
			return
		end
		if env.Pet.Parent then
			env.PetShow(false) -- the small one is not in these pictures
		end
		env.AvatarAt(CF(0, -90, 120)) -- nor is he: the lens is his eyes
		local t = math.max(w - AT[shot], 0)
		if beat ~= "birth" or t > out + 0.05 then
			env.Cloud.Hide()
		end
		L.T = w
		if L.Was ~= shot then
			L.From, L.Was, follow, L.Began = beatOf[L.Was or ""], shot, nil, AT[shot]
			table.clear(hits)
		end
		if beat ~= "bend" and L.Paw then
			beside(0, 1, false)
		end
		if beat ~= "bend" then
			L.Near = false
		end
		BEAT[beat](t, LEN[shot], w)
		close.Light.Brightness = if beat == "roar" or beat == "hero" then 0 else 0.8 * (o.Bright or 1)
		set:Put(close, CF(bends.X - (math.min(wide, 10) + 16) * side, bends.Y + 0.05 * high, bends.Z + reach + 12))
		if not calm then -- his breath, and how he flinches
			cam.At += V(0, 0.14 * sin(1.7 * w), 0)
			for _, h in hits do
				local s = w - h[1]
				if s >= 0 and s < 1.2 then
					local a = h[2] * exp(-5.5 * s)
					cam.At += V(0, 0.75 * a * sin(17 * s), 0.7 * a)
					cam.Up += rad(1.9) * a * sin(15 * s + 0.6)
				end
			end
			cam.At = V(cam.At.X, math.max(cam.At.Y, 1.1), cam.At.Z)
		end
	end
	return L
end

return M
