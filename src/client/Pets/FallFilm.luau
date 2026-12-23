--!strict
-- FallFilm (2026-12-21, docs/FILM_PLAN.md film 1 "Stolen"): what a player sees from the end of the wings' power to the pick.
-- The whole film, 38 s: gold evening over the cloud canyon with three sky pets, the storm's shadow, the monster shown by three
-- flashes, his roar, the pets dragged off, the dive after them, his hand out of the sea, fingertips and a paw almost touching,
-- the fist, the fall through the clouds, out of the storm's belly as burning meteors, down with him to the section's plain, the
-- clouds' strikes and his own, the crater, and the three storm clouds smouldering round it. The short cut, 13 s (landings from the
-- 4th on, in a section already seen): the monster and his roar, the hand's swat, the meteors, the crash.
-- Each beat below owns one shot (Cine/Film): its camera, its sounds and shakes, and a Step that places everybody from the
-- scene's own clock, so slow motion slows them all. WakeReveal owns the character, the poses, the screen and the pick.
--   New(x) -> F           x = WakeReveal's hands (see the type), builds the set
--   F.Length              scene seconds
--   F.Step(dt) -> number  once a frame; returns the scene time that passed. F.Body = the character's CFrame in the world, nil once
--                         it is on the ground (WakeReveal's own ground pose takes over); F.Wind = how fast the air rushes up past it;
--                         F.Flail = how hard the limbs flutter, 0..1
--   F.View() -> CFrame, fov;  F.Done()
--   F.Settle()            a skip: the crater, the clouds and the player as the last shot leaves them
--   F.Leave()             the pick begins: the lens and the colours go back; the monster walks on over the horizon in F.Idle(dt)
--   F.Destroy()
-- Stage space (FallStage): 700 studs over the crash plain (WakeSets); -Z ahead. ground(v) = a plain point in stage space.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local PetsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("PetsConfig") :: ModuleScript) :: any
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme") :: ModuleScript) :: any
local Client = (script.Parent :: Instance).Parent :: Instance
local Film = require(Client:WaitForChild("Cine"):WaitForChild("Film") :: ModuleScript) :: any
local FallStage = require((script.Parent :: Instance):WaitForChild("FallStage", 10) :: ModuleScript) :: any
local CutsceneArt = require((script.Parent :: Instance):WaitForChild("CutsceneArt", 10) :: ModuleScript) :: any
local WakeSets = require((script.Parent :: Instance):WaitForChild("WakeSets", 10) :: ModuleScript) :: any
local Meteors = require((script.Parent :: Instance):WaitForChild("Meteors", 10) :: ModuleScript) :: any

local M = {}

export type Hands = {
	env: any, set: CFrame, calm: boolean, full: boolean, J: any?, slots: { any }, site: any, rarityOf: (number) -> (string, any),
	pose: (string, number, ((number) -> number)?) -> (), wings: (string?) -> (), sfx: (string, any?) -> (), shake: (number, number) -> (),
	hitstop: (number) -> (), flash: (number) -> (), shed: (number) -> (), gaze: ((() -> Vector3?)?) -> (), limb: (string) -> BasePart?,
	cover: (number, Color3) -> (), -- the whole picture under one colour, 0..1
	land: () -> (), -- the character is on the ground at the site's Player spot from here on (WakeReveal's ground mode)
	face: (Vector3, number) -> (), -- it turns to a set point
}

local UP, WHITE = Vector3.yAxis, Color3.new(1, 1, 1)
local RGB = Color3.fromRGB
local rad, sin, cos, exp, clamp, PI = math.rad, math.sin, math.cos, math.exp, math.clamp, math.pi
local HIGH = FallStage.HIGH
local STORM, STORM_DEEP, BOLT = RGB(96, 82, 138), RGB(64, 54, 100), RGB(196, 180, 255)
local PALE = RGB(152, 142, 196) -- cloud behind the hand
local function night(contrast: number, saturation: number, i: number): any -- the storm's colour over the picture; more contrast than this drowns the dark set
	return { Tint = Color3.fromRGB(230, 224, 250), Contrast = contrast, Saturation = saturation, In = i }
end
local EMBER, VIOLET = RGB(255, 186, 96), RGB(170, 120, 255)

local function V(x: number, y: number, z: number): Vector3
	return Vector3.new(x, y, z)
end
local function smooth(x: number): number
	x = clamp(x, 0, 1)
	return x * x * (3 - 2 * x)
end
local function out3(x: number): number
	return 1 - (1 - clamp(x, 0, 1)) ^ 3
end
local function rnd(n: number): number -- a repeatable random 0..1
	local x = sin(n * 127.1 + 311.7) * 43758.5453
	return x - math.floor(x)
end
local function span(n: number, a: number, b: number): number
	return a + (b - a) * rnd(n)
end

function M.New(x: Hands): any
	local env, calm, J, sfx = x.env, x.calm, x.J, x.sfx
	local SP = x.set * CFrame.new(0, HIGH, 0)
	local S = FallStage.New(SP, calm)
	S.Sky(if x.full then "Solar" else "Storm") -- its pictures take a third of a second to come: under the cover
	local F: any = { Body = SP * CFrame.new(0, 60, 0), Wind = 0, Flail = 0 }
	local film: any = nil
	local site = x.site
	local function ground(v: Vector3): Vector3
		return Vector3.new(v.X, v.Y - HIGH, v.Z)
	end

	-- the character in stage space; rel() = a point that travels with it
	local P, R = V(0, 60, 0), CFrame.identity
	local function rel(a: number, b: number, c: number): () -> Vector3
		local v = V(a, b, c)
		return function(): Vector3
			return SP * (P + v)
		end
	end
	local function lean(deg: number, roll: number?, yaw: number?): CFrame -- tipped forward, banked
		return CFrame.Angles(0, yaw or 0, 0) * CFrame.Angles(0, 0, roll or 0) * CFrame.Angles(-rad(deg), 0, 0)
	end

	-- the cast --------------------------------------------------------------------------------------------------------------------
	local A = CutsceneArt.StormMonster()
	A.model.Parent = nil
	local H = CutsceneArt.StormHand()
	local function show(m: Model?, on: boolean)
		if m and (m.Parent ~= nil) ~= on then
			m.Parent = if on then workspace else nil
		end
	end
	local petOf: { { m: Model, at: CFrame, mid: number } } = {}
	local pvc = env.pvc
	for i, s in x.slots do
		local size = tonumber(PetsConfig.Footprint[s.SpeciesId]) or 4.4
		local d = { SpeciesId = s.SpeciesId, Rarity = (x.rarityOf(tonumber(s.Tier) or 1)), SizeTier = "Normal", Scale = clamp(4.6 / size, 0.4, 1.4) }
		local ok, m = pcall(function()
			return pvc.SpawnAerialPet(d, SP * CFrame.new(P), 0, { Walk = true, GroundY = SP.Y - 900 })
		end)
		if ok and m then
			pcall(pvc.SetRevealAir, m, true)
			local _, ext = m:GetBoundingBox()
			petOf[i] = { m = m, at = CFrame.new(P), mid = 1.2 + 0.45 * ext.Y } -- an airborne pet hangs 1.2 over its pivot
		end
	end
	local function pet(i: number, v: Vector3, r: CFrame?) -- v = its middle
		local p = petOf[i]
		if p then
			p.at = CFrame.new(v) * (r or CFrame.identity)
			pvc.MoveRevealPet(p.m, SP * p.at * CFrame.new(0, -p.mid, 0), true)
		end
	end
	local function dropPets()
		for i, p in petOf do
			pvc.RemoveRevealPet(p.m)
			petOf[i] = nil
		end
	end
	-- cloud i of the pick, its middle at a stage point
	local function cloud(i: number, v: Vector3, spin: CFrame?)
		if J then
			J.Air(i, SP * CFrame.new(v) * CFrame.Angles(0, PI, 0) * (spin or CFrame.identity) * CFrame.new(0, -J.Mid[i], 0))
		end
	end
	local n = #x.slots
	-- the pets round the player: loose, close, frightened
	local WIDE = { V(-9, 2.5, -8), V(10.5, -2, -3), V(-3, 6.5, 9) }
	local SIDE = { V(2, 1.2, -10), V(2, -3.0, 9.5), V(4, 5.9, -2) }
	local HUDDLE = { V(-5.8, 1.5, 2), V(3.4, -4.6, 1.5), V(-0.5, 6, 4) }
	local BLOWN = { V(-10.5, 2.5, 5), V(23, 3, -3), V(-13.5, 8.6, 1) } -- by the roar, clear of the face
	local function fly(form: { Vector3 }, T: number, form2: { Vector3 }?, k: number?)
		for i = 1, n do
			local v = form[i] or form[1]
			if form2 then
				v = v:Lerp(form2[i] or form2[1], k or 0)
			end
			local w = if calm then 0 else 1
			pet(i, P + v + V(0.5 * sin(T * 1.3 + i * 2), 0.8 * sin(T * 1.9 + i * 2.4), 0.6 * sin(T * 1.1 + i)) * w, CFrame.Angles(rad(6) * sin(T * 2 + i), 0, rad(10) * sin(T * 1.5 + i * 1.7) * w))
		end
	end
	-- the storm's grip on a pet: three dark lumps of cloud turning round it
	local function grip(i: number, v: Vector3, T: number, k: number, size: number)
		for j = 1, 3 do
			local a = T * 7 + j * 2 * PI / 3 + i
			local r = size * (1.5 - 0.95 * k)
			S.Wad(3 * (i - 1) + j, CFrame.new(v + V(cos(a) * r, 0.5 * r * sin(a * 1.3) - 0.25 * size, sin(a) * r)) * CFrame.Angles(a, a * 0.7, 0), math.max(size * k, 0.05), if j == 2 then STORM_DEEP else STORM)
		end
	end

	-- light that is not the sky's: a cold lamp on a face, the comets, the crater's stones ----------------------------------------
	local rig = Instance.new("Folder")
	rig.Name = "FallFilm"
	rig.Parent = workspace
	local function bare(size: Vector3): Part
		local p = Instance.new("Part")
		p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
		p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
		p.Size, p.Transparency = size, 1
		p.CFrame = SP * CFrame.new(0, -4000, 0)
		p.Parent = rig
		return p
	end
	local lamp = bare(Vector3.one)
	local lampLight = Instance.new("PointLight")
	lampLight.Color, lampLight.Range, lampLight.Brightness, lampLight.Shadows = RGB(206, 214, 255), 30, 0, false
	lampLight.Parent = lamp
	local lampK = 0
	local function strike(k: number) -- lightning: the sky, the set and the face
		S.Flash(k)
		if not calm then
			lampK = math.max(lampK, k)
		end
	end
	local fire = Meteors.New(SP, n, calm)
	-- ground thrown up by the crash: clods in the section's own colours
	local clods: { { p: BasePart, v: Vector3, w: Vector3 } } = {}
	for i = 1, 20 do
		local src = CutsceneArt.FilmCloud(if i % 2 == 0 then "Clod1" else "Clod2")
		if src then
			local p = src:Clone()
			p.Size = src.Size * span(i, 0.3, 1.15)
			p.Color = site.Cover[1 + i % 2]:Lerp(WHITE, 0.12)
			p.CFrame = SP * CFrame.new(0, -4000, 0)
			p.Parent = rig
			local a = 2 * PI * (i + rnd(i)) / 20
			table.insert(clods, { p = p, v = V(cos(a) * span(i + 9, 12, 44), span(i + 19, 40, 84), sin(a) * span(i + 9, 12, 44)), w = V(span(i + 3, -9, 9), span(i + 4, -6, 6), span(i + 5, -9, 9)) })
		end
	end
	-- the fire's light on the ground: there from the start, as a light switched on this far from the hub takes seconds to come
	local blaze = bare(Vector3.one)
	local blazeLight = Instance.new("PointLight")
	blazeLight.Color, blazeLight.Range, blazeLight.Brightness, blazeLight.Shadows = RGB(255, 168, 88), 60, 0, false
	blazeLight.Parent = blaze
	-- soft smoke (a 4x4 flipbook, once through its life), its rate 0 until it is asked for
	local smokeImg = UITheme.asset("vfx_smoke_fb")
	local function seq(t: { { number } }): NumberSequence
		local k = {}
		for i, q in t do
			k[i] = NumberSequenceKeypoint.new(q[1], q[2])
		end
		return NumberSequence.new(k)
	end
	local function smokeOf(p: Part, near: Color3, far: Color3, size: { { number } }, alpha: { { number } }, o: any): ParticleEmitter
		local e = Instance.new("ParticleEmitter")
		e.Texture = smokeImg or ""
		e.FlipbookLayout, e.FlipbookMode = Enum.ParticleFlipbookLayout.Grid4x4, Enum.ParticleFlipbookMode.OneShot
		e.Color, e.Size, e.Transparency = ColorSequence.new(near, far), seq(size), seq(alpha)
		e.Rate, e.LightInfluence, e.Rotation = 0, 0.8, NumberRange.new(0, 360)
		for k, v in o do
			(e :: any)[k] = v
		end
		e.Parent = p
		return e
	end
	-- smoke off the clouds that have come down, until the pick is made
	local smoke: { ParticleEmitter } = {}
	local function smoulder(on: boolean)
		if on and smokeImg and #smoke == 0 then
			for i = 1, n do
				local p = bare(V(2.4, 0.2, 1.6))
				p.CFrame = x.set * CFrame.new(site.Clouds[i] + V(0, 3, 0))
				table.insert(smoke, smokeOf(p, RGB(92, 80, 140), RGB(150, 140, 190), { { 0, 0.8 }, { 1, 3.4 } }, { { 0, 1 }, { 0.2, 0.55 }, { 1, 1 } },
					{ Lifetime = NumberRange.new(1.2, 1.9), Speed = NumberRange.new(2, 3.4), Rate = if calm then 3 else 7, SpreadAngle = Vector2.new(14, 14) }))
			end
		elseif not on then
			for _, e in smoke do
				e.Enabled = false
			end
		end
	end
	-- one burst of it from a stage point: `dir` = where to, its length the speed; `wide` = degrees apart; `size` = first and last
	local function gust(v: Vector3, dir: Vector3, wide: Vector2, count: number, size: { number }, life: number, drag: number, color: Color3)
		if not smokeImg then
			return
		end
		local p = bare(V(0.8 * size[1], 0.3 * size[1], 2))
		p.CFrame = SP * CFrame.lookAt(v, v + dir)
		smokeOf(p, color:Lerp(WHITE, 0.3), color, { { 0, size[1] }, { 1, size[2] } }, { { 0, 0.15 }, { 0.5, 0.45 }, { 1, 1 } }, { Lifetime = NumberRange.new(0.7 * life, life),
			Speed = NumberRange.new(0.5 * dir.Magnitude, dir.Magnitude), Drag = drag, SpreadAngle = wide, EmissionDirection = Enum.NormalId.Front }):Emit(math.ceil(count / (if calm then 2 else 1)))
	end
	-- the crash's dust: a wall rolling out over the ground, past the lens, and a column over the crater
	local DUST: Color3 = RGB(236, 226, 205):Lerp(site.Cover[2], 0.15)
	local DIRT: Color3 = RGB(158, 130, 128):Lerp(site.Cover[2], 0.2) -- its lumps: the sun and the fire light them on top of it
	local SMOKE: Color3 = RGB(104, 88, 122)
	local function plume()
		local mid = ground(V(2, 2, 3))
		for i = 1, 12 do
			local d = V(cos(i * PI / 6), 0.05, sin(i * PI / 6))
			gust(mid + 9 * d, 100 * d, Vector2.new(15, 9), 4, { 9, 34 }, 2.3, 2.4, DUST)
		end
		gust(mid, V(0.5, 105, 0), Vector2.new(17, 17), 20, { 10, 30 }, 2.5, 2, DUST)
	end

	-- the villain's places ---------------------------------------------------------------------------------------------------------
	local BIG = 18 -- 300 studs tall
	local function monster(v: Vector3, yaw: number, k: number)
		show(A.model, true)
		A.Place(SP * CFrame.new(v) * CFrame.Angles(0, yaw, 0), k)
	end
	local function hide()
		A.Set({ eyes = 0, mouth = 0, fists = 0.75, swing = 0, dark = 1, clench = 0 })
	end
	local function hand(cf: CFrame, k: number, curl: number, thumb: number)
		if H then
			show(H.model, true)
			H.Set({ curl = curl, thumb = thumb })
			H.Place(SP * cf, k)
		end
	end
	local function away() -- both out of the picture
		show(A.model, false)
		show(H and H.model, false)
	end

	-- the beats --------------------------------------------------------------------------------------------------------------------
	local shots: { any }, cues: { any }, beats: { any } = {}, {}, {}
	local T0 = 0
	local function beat(name: string, len: number, shot: any, enter: () -> (), step: (s: number, u: number, dt: number) -> (), list: { { any } })
		shot.At = T0
		table.insert(shots, shot)
		table.insert(beats, { name = name, at = T0, len = len, enter = enter, step = step })
		for _, c in list do -- { second in the beat, sound key | function | shake { amount, seconds }, sound options }
			local e: any = { At = T0 + c[1] }
			if type(c[2]) == "string" then
				e.Sfx, e.Opts = c[2], c[3]
			elseif type(c[2]) == "table" then
				e.Shake = c[2]
			else
				e.Do = c[2]
			end
			table.insert(cues, e)
		end
		T0 += len
	end
	local function petCry(k: number, volume: number, pitch: number): () -> ()
		return function()
			sfx("PetYelp", { Volume = volume, Pitch = pitch + 0.12 * k })
		end
	end

	-- 1. a crane up out of the sea, over the player and the three pets, to the whole canyon in gold
	local function crane(len: number)
		beat("crane", len, { Pace = 1.2, Mm = { 20, 22 }, Hand = 0.15,
			Cam = if calm then rel(2, 21, 58) else { rel(27, -31, 38), rel(17, -9, 44), rel(6, 13, 53), rel(1, 24, 60) },
			Look = if calm then rel(0, -6, -100) else function(): Vector3
				return SP * (P + V(0, 0, -8):Lerp(V(0, -9, -120), smooth((film.T / len - 0.4) / 0.6)))
			end,
			Grade = { Tint = RGB(255, 244, 230), Contrast = 0.06, Saturation = 0.06, In = 0.05 } }, function()
			S.Layout("canyon")
			S.Light("gold", 0)
			S.Dark(-9999)
			x.pose("flight", 0.05)
			x.wings("fly")
			F.Flail = 0.12
			-- thin clouds by the camera's way up and across the player's way
			for i, q in { { 20, 12, 8, 30 }, { 40, 20, -8, 34 }, { 25, 38, -22, 16 }, { -8, 50, -14, 18 }, { 16, 72, -46, 14 }, { -44, 46, -150, 44 }, { 38, 40, -190, 40 }, { -24, 66, -240, 34 } } do
				S.Puff(i, CFrame.new(q[1], q[2], q[3]) * CFrame.Angles(0, i, 0), q[4], RGB(252, 220, 184))
			end
		end, function(s, u, dt)
			P = V(0, 60 + 1.4 * sin(s * 1.7), -40 * s)
			R = lean(64, rad(5) * sin(s * 1.4))
			fly(WIDE, s)
		end, {
			{ 0, "BedSky", { FadeIn = 0.4 } }, { 0, "CueCalm" }, { 0.02, "WhooshLow", { Volume = 0.6 } }, { 0.3, "GlideWind", { Volume = 0.3 } },
			{ 1.3, "WhooshBy", { Volume = 0.35, Pitch = 0.9 } }, { 1.7, "PetGreet", { Volume = 0.2, Pitch = 1.3 } }, { 2.2, "PetGreet", { Volume = 0.2, Pitch = 1.5 } },
		})
	end

	-- 2. side tracking: the player looks from pet to pet, one rolls over for them
	local function side(len: number)
		local z0 = -40 * T0
		beat("side", len, { Pace = 1.2, Mm = 43, Hand = 0.2, Soft = 0.25, Cam = { rel(-15, -1.5, -30), rel(-26, 0.5, -20) }, Look = { rel(1.5, 2.6, -1), rel(1.5, 2.4, -1.5) } }, function()
			S.Layout("gap") -- past a break in the wall: the evening sky, far towers, the sea under them
			S.Puffs0()
			for i = 1, 5 do -- between the lens and the wall; the first two pass under the lens (never through it: a cut-open lump filled the frame)
				local near = i <= 2
				S.Puff(i, CFrame.new(if near then -7 else span(i, 20, 46), if near then 52 else 60 + span(i + 7, -9, 9), z0 - 16 * i - 6), if near then 13 else 30, RGB(252, 222, 188))
			end
			for i, q in { { 424, 176, 386, 230 }, { 820, 290, 150, 330 }, { 864, 120, 500, 420 }, { 300, 236, 380, 130 }, { 640, 90, 250, 260 } } do -- banks far out over the sea
				S.Puff(5 + i, CFrame.new(q[1], q[2], q[3] + z0 + 112) * CFrame.Angles(0, 0.9 + 0.4 * i, 0), q[4], RGB(250, 206, 178))
			end
		end, function(s, u, dt)
			P = V(0, 60 + 0.9 * sin(s * 2), z0 - 40 * s)
			R = lean(66, rad(4) * sin(s * 1.6))
			fly(SIDE, s)
			local roll = smooth((s - 0.75) / 0.75)
			if petOf[1] and roll > 0 and roll < 1 and not calm then -- the roll, with a little rise at its top
				pet(1, P + SIDE[1] + V(0, 2.2 * sin(PI * roll), 0), CFrame.Angles(0, 0, 2 * PI * roll))
			end
			local i = if s < 0.35 then 3 elseif s < 1.45 then 1 else 2
			x.gaze(function(): Vector3?
				return if petOf[i] then SP * petOf[i].at.Position else nil
			end)
		end, {
			{ 0.05, "PetGreet", { Volume = 0.35, Pitch = 1.35 } }, { 0.8, "WhooshBy", { Volume = 0.45, Pitch = 1.3 } }, { 1.15, "PetJoy", { Volume = 0.45 } },
		})
	end

	-- 3. the light dies: the storm's shadow comes up the canyon over the sea
	local function shadow(len: number)
		local z0 = -40 * T0
		beat("shadow", len, { Pace = 1.12, Mm = { 28, 26 }, Hand = 0.3, Cam = { rel(11, 9, 27), rel(6, 7.5, 32) }, Look = { rel(0, 4, -70), rel(0, 8, -80) },
			Grade = night(0.04, -0.14, 2.2) }, function()
			S.Layout("canyon")
			S.Puffs0(STORM)
			S.Light("clear", 0.45)
			x.gaze(nil)
		end, function(s, u, dt)
			P = V(0, 60 + 0.5 * sin(s * 2), z0 - 38 * s)
			R = lean(62 - 14 * u, rad(3) * sin(s * 2))
			fly(WIDE, s, HUDDLE, smooth((s - 0.7) / 0.8))
			local f = clamp((s - 0.1) / 1.15, 0, 1)
			local z = P.Z - 1100 + 1330 * f ^ 1.5
			S.Dark(if f >= 1 then 9999 else z)
			S.Shade(if s < 1.7 then z else nil, 1 - smooth((s - 1.2) / 0.45))
			S.Swell(0.6 * smooth(s / len))
		end, {
			{ 0, "CueDread" }, { 0.05, "RiserReverse", { Volume = 0.5 } }, { 0.6, "GlideWind", { Stop = true, FadeOut = 0.8 } }, { 0.1, "WhooshBig", { Volume = 0.6, Land = 1.1 } }, { 0.7, function()
				S.Light("storm", 0.5)
			end }, { 0.05, function()
				S.Sky("Storm")
			end }, { 1.05, "HitSub", { Volume = 0.8 } }, { 1.08, { 0.6, 0.6 } }, { 1.0, "BedStorm", { FadeIn = 0.6 } }, { 1.3, petCry(1, 0.3, 0.9) },
		})
	end

	-- x, y, z, width, studs a second: what stands behind them in the next shot's long lens
	local BEHIND = { { 4, 52, 52, 26, 3 }, { 30, 78, 60, 30, -3 }, { 58, 50, 100, 46, 5 }, { 12, 74, 112, 50, 4 }, { 72, 86, 120, 44, -5 }, { 40, 60, 190, 90, 3 }, { 96, 78, 210, 100, 4 }, { -8, 96, 200, 90, 3 } }
	local MIDST = RGB(142, 128, 192)
	-- 4. the face: it turns from the pets to what is up there, and the lightning lights it
	local function face(len: number)
		local mark = V(0, 60, 0)
		beat("face", len, { Pace = 1.3, Mm = { 78, 90 }, Hand = 0.35, Soft = 0.6, Cam = { rel(-4.6, 0.7, -9.6), rel(-2.6, 0.9, -10.4) }, Look = { rel(0.15, 1.6, 0), rel(0, 1.7, 0) },
			Grade = night(0.05, -0.14, 0.1) }, function()
			S.Layout("arena", 0)
			S.Dark(9999)
			S.Shade(nil, 0)
			S.Light("dread", 0)
			x.wings("ride") -- folded: spread, their tips hung before the lens
			x.pose("stand", 0.05)
			F.Flail = 0.1
			x.gaze(function(): Vector3?
				return SP * (mark + V(9, -1, -3))
			end)
			S.Rain(0.7)
			hide()
			monster(V(0, -52, -290), PI, BIG) -- in his place behind the lens already: put into the world at the next cut, he came three frames late
		end, function(s, u, dt)
			P = mark + V(0, 0.35 * sin(s * 2.4), 0)
			R = lean(8)
			for i, q in BEHIND do -- the storm that has closed behind them, rolling, in three depths
				S.Puff(i, CFrame.new(q[1] + q[5] * s, q[2], q[3]) * CFrame.Angles(0, i + 0.05 * s, 0), q[4], if q[3] < 70 then STORM else MIDST)
			end
			for i = 1, n do
				pet(i, P + (({ V(6, -2.6, 12), V(-8, 2.2, 15), V(1, 5.4, 20) })[i] or V(6, -2, 12)) + V(0, 0.4 * sin(s * 2 + i), 0))
			end
			lamp.CFrame = SP * CFrame.new(P + V(-2.5, 4.5, -8))
			lampK = if calm then 0.55 else lampK -- no lightning under Reduced Motion: a steady light on the face
		end, {
			{ 0.3, function()
				x.gaze(function(): Vector3?
					return SP * (mark + V(0, 26, -60))
				end)
			end }, { 0.5, function()
				strike(1)
				x.pose("gasp", 0.22, out3)
			end }, { 0.5, "HitThunder1", { Volume = 0.8 } }, { 0.52, { 0.35, 0.4 } }, { 0.62, "BreathIn", { Volume = 0.5 } }, { 0.92, function()
				strike(0.55)
				S.Bolt(V(66, 118, 170), V(54, 48, 170), 1.6)
			end },
		})
	end

	-- the monster in front of the player at stage z 0: 300 studs tall, his face 200 studs away and 120 up
	local FACE, MOUTH = V(0, 124, -200), V(0, 63, -196)
	local function rise(s: number, len: number)
		monster(V(0, -52 + 34 * smooth(s / len), -290), PI, BIG)
	end
	-- a cloud blown out of his mouth in every direction, past the lens (the roar), and the canyon blown apart
	local function roarRing(s: number, back: number)
		for i = 1, 22 do
			local a = 2 * PI * (i + 0.4 * rnd(i)) / 22
			local d = clamp(s - 0.03 * rnd(i + 30), 0, 9)
			local out = 64 + 185 * out3(d / 1.1) * span(i + 60, 0.75, 1.1) -- from round his mouth, never over it
			local z = MOUTH.Z + 330 * d * span(i + 90, 0.85, 1.15)
			S.Wad(i, CFrame.new(MOUTH.X + cos(a) * out, MOUTH.Y + sin(a) * out * 0.62, z) * CFrame.Angles(i + 5 * d, 2 * d, i), 6 + 56 * clamp(d / 0.8, 0, 1), if i % 3 == 0 then STORM else PALE)
		end
		S.Push(out3(s / 0.7) * back)
		P = V(0, 60 + 1.5 * sin(s * 9) * exp(-s * 2), 9 * out3(s / 0.5) + 3 * s)
	end
	local function ring(radius: number) -- a wave of his voice, out of his mouth at the lens
		if env.stage then
			env.stage.Shockwave(SP * (MOUTH + V(0, 0, 14)), BOLT, radius, 0.9, CFrame.Angles(rad(90), 0, 0))
		end
	end
	local function roarCues(at: number): { { any } }
		return { { at + 0.2, function()
			ring(210)
		end }, { at + 0.42, function()
			ring(250)
		end }, { at, "MonsterRoar", { Volume = 1, For = 3, FadeOut = 1.5 } }, { at, "HitBoom", { Volume = 0.8, For = 2, FadeOut = 1.2 } }, { at + 0.04, { 2.4, 1.3 } }, { at + 0.35, "WhooshBig", { Volume = 0.8 } }, { at + 0.3, "FeatherFlutter", { Volume = 0.6 } }, { at, function()
			A.Set({ mouth = 1, fists = 1, clench = 1, dark = 0 })
			strike(0.8)
			ring(170)
			gust(MOUTH + V(0, 0, 10), V(6, -4, 330), Vector2.new(32, 18), 18, { 26, 120 }, 1.3, 1.1, PALE)
			x.pose("shield", 0.1, out3)
			x.wings("ride")
			S.Streaks(1.6)
			F.Flail = 0.9
		end }, { at + 0.4, function()
			x.pose("gustHit", 0.22, out3)
			x.shed(9)
		end }, { at + 0.85, function()
			x.shed(5)
			S.Streaks(0)
		end } }
	end
	-- the flashes that show him: his outline, his eyes, all of him
	local function outline()
		strike(1)
		S.Bolt(V(-330, 470, -560), V(-250, -10, -520), 8)
	end
	local function eyes()
		strike(0.8)
		A.Set({ eyes = 1 })
		S.Bolt(V(300, 480, -620), V(350, -10, -560), 8)
	end
	local function whole()
		strike(1)
		A.Set({ dark = 0.0, mouth = 0.35, clench = 0.6 })
		S.Light("storm", 0.25)
		S.Bolt(V(-180, 520, -640), V(-290, -10, -430), 9)
		S.Bolt(V(230, 520, -640), V(280, -10, -430), 9)
	end

	-- 5. from the player's back up and up the monster, three flashes
	local function giant(len: number)
		beat("giant", len, { Pace = 1.12, Mm = { 24, 22 }, Hand = 0.25, Ease = "InOut", Cam = { rel(8, -3.5, 17), rel(18, -3.5, 32), rel(28, 5, 52) },
			Look = { V(0, 46, -200), V(0, 100, -250), V(0, 131, -290) }, Grade = night(0.04, -0.1, 0.1) }, function()
			S.Layout("arena", 0)
			S.Light("dread", 0)
			S.Rain(1)
			hide()
			x.pose("sputter", 0.1)
			x.wings("hover")
			x.gaze(function(): Vector3?
				return SP * FACE
			end)
		end, function(s, u, dt)
			P = V(0, 60 + 0.4 * sin(s * 2), 0)
			R = lean(4)
			rise(s, len)
			fly(HUDDLE, s)
		end, {
			{ 0.05, "RainLoop", { Volume = 0.4, FadeIn = 0.3 } }, { 0.5, outline }, { 0.5, "HitBraam", { Volume = 0.8, For = 2, FadeOut = 1.5 } }, { 0.55, "HitThunder1", { Volume = 0.8, For = 2, FadeOut = 1.5 } }, { 0.55, { 0.5, 0.5 } },
			{ 1.35, eyes }, { 1.35, "HitThunder2", { Volume = 0.8, For = 2, FadeOut = 1.5 } }, { 1.4, "MonsterGrowl", { Volume = 0.8 } }, { 1.4, { 0.5, 0.5 } }, { 1.75, petCry(1, 0.3, 0.9) },
			{ 2.2, whole }, { 2.2, "HitBraam", { Volume = 1, Pitch = 0.92, For = 2, FadeOut = 1.5 } }, { 2.22, "HitThunder1", { Volume = 0.9, Pitch = 0.9, For = 2, FadeOut = 1.5 } }, { 2.22, { 0.9, 0.7 } }, { 1.8, "RiserShort", { Volume = 0.6, Land = len - 1.8 } },
			{ len - 0.4, "Hush", { For = 0.8, To = 0.06 } }, { 2.75, "MonsterBreath", { Volume = 0.9, Over = true } }, { 2.8, function() -- the breath before the roar: all else goes quiet
				A.Set({ mouth = 0.12, fists = 0.55 })
			end },
		})
	end

	-- 6. the roar
	local function roar(len: number)
		beat("roar", len, { Pace = 1.25, Mm = { 26, 22 }, Hand = 0.8, Cam = { V(9, 60, 26), V(11, 61, 38) }, Look = { V(0, 88, -200), V(0, 96, -200) } }, function()
			S.Puffs0()
		end, function(s, u, dt)
			roarRing(s, 1)
			R = lean(-14 * smooth(s / 0.3) + 6 * u, rad(9) * sin(s * 7) * exp(-s * 1.5))
			rise(9, 1)
			for i = 1, n do -- the pets tumble back past the player
				local d = out3(s / 0.9)
				pet(i, P + HUDDLE[i]:Lerp(BLOWN[i], d), CFrame.Angles(2.2 * s * PI * (if i == 2 then -1 else 1), 0, 1.4 * s))
			end
		end, roarCues(0.02))
	end

	-- 7. a whip over to the pets, dragged off down the canyon; he goes under after them
	local function dragged(i: number, s: number): Vector3
		local k = clamp((s - 0.08 * i) / 1.4, 0, 1)
		local a = HUDDLE[i] or HUDDLE[1]
		return V(a.X + ({ -9, 12, 2 })[i] * k * 2, 62 + a.Y - 22 * k + 3 * sin(9 * s + i), 6 - 175 * k ^ 1.7)
	end
	local function drag(len: number)
		local t0 = T0
		beat("drag", len, { Pace = 1.2, Mm = { 30, 32 }, Hand = 0.55, Blend = 0.24, Cam = { rel(9, -1, 19), rel(8, 0.6, 16) }, Look = { function()
			return SP * dragged(3, math.max(film.T - t0, 0)):Lerp(P + V(0, 1, -24), 0.55)
		end } }, function()
			S.Wads0()
			S.Push(0)
			x.pose("reachOut", 0.2, out3)
			x.wings("flare")
			A.Set({ mouth = 0, clench = 1, fists = 1 })
			F.Flail = 0.35
			x.gaze(function(): Vector3?
				return if petOf[3] then SP * petOf[3].at.Position elseif petOf[1] then SP * petOf[1].at.Position else nil
			end)
		end, function(s, u, dt)
			P = V(0, 60 + 0.5 * sin(s * 5), 9 - 9 * smooth(s / len))
			R = lean(34 + 22 * u, rad(4) * sin(s * 6))
			local z = -290 - 60 * s - 55 * math.max(s - 0.35, 0) ^ 2
			monster(V(24, -18 - 218 * smooth((s - 0.05) / 0.55), z), PI * (1 - smooth((s - 0.1) / 0.5)), BIG) -- he goes under; only the horns race off, the pets in their wake
			for j = 0, 9 do -- the sea thrown up on both sides of them
				local d = clamp(s - 0.3 - 0.04 * (j // 2), 0, 9)
				local side = if j % 2 == 0 then -1 else 1
				S.Wad(10 + j, CFrame.new(24 + side * (70 + 26 * (j // 2) + 30 * d), 2 + 46 * d - 60 * d * d, z + 30 + 60 * (j // 2)) * CFrame.Angles(j + d, j, 0), (38 + 7 * (j % 3)) * smooth(d / 0.25), if j % 3 == 0 then STORM else PALE)
			end
			for i = 1, n do
				local v = dragged(i, s)
				local k = smooth(s / 0.9)
				pet(i, v, CFrame.Angles(0, PI, 0) * CFrame.Angles(0.5 * sin(s * 6 + i), 0, 0.6 * sin(s * 5 + i)))
				grip(i, v, s, 0.35 + 0.35 * k, 5 + 2 * k)
			end
		end, {
			{ 0, "WhipPan", { Volume = 0.7 } }, { 0.12, petCry(0, 0.6, 1) }, { 0.45, petCry(1, 0.55, 1.1) }, { 0.85, petCry(2, 0.4, 1.2) },
			{ 0.1, "WhooshBig", { Volume = 0.7, Pitch = 0.85 } }, { 0.3, "HitSub", { Volume = 0.6 } }, { 1.2, "WingSlam", { Volume = 0.7 } }, { 0.22, function()
				gust(V(24, 4, -280), V(2, 95, 0), Vector2.new(62, 62), 16, { 50, 130 }, 1.6, 1.6, PALE)
			end },
		})
	end

	-- 8. the dive after them: walls racing by, lightning left and right, cloud past the lens
	local STRIKES = { { 0.32, 1 }, { 0.8, -1 }, { 1.2, 1 }, { 1.62, -1 }, { 2.05, 1 }, { 2.45, -1 } }
	local function dive(len: number)
		local t0 = T0
		local speed = if calm then 60 else 190
		local function way(s: number): Vector3
			return V(15 * sin(2.1 * s + 0.3), 66 - 10 * s + 3 * sin(1.8 * s), 70 - speed * s)
		end
		beat("dive", len, { Pace = 1.08, Mm = { 24, 20 }, Hand = 0.7, Roll = { -11, 10 }, Cam = { function()
			local w = way(film.T - t0)
			return SP * V(w.X * 0.62 + 1.5, w.Y + 5.2, w.Z + 17)
		end }, Look = { function()
			local w = way(film.T - t0 + 0.16)
			return SP * V(w.X * 0.9, w.Y - 0.5, w.Z)
		end }, Grade = night(0.06, -0.08, 0.05) }, function()
			S.Layout("canyon")
			S.Dark(9999)
			S.Tone(PALE)
			S.Light("storm", 0)
			S.Rain(1)
			S.Streaks(1)
			S.Wads0()
			away()
			x.pose("flight", 0.12, out3)
			x.wings("fly")
			F.Flail = 0.3
			x.gaze(nil)
			for i = 10, if calm then 9 else 23 do -- lumps the camera only just misses
				local s = 0.18 + 0.19 * (i - 10)
				local w = way(s)
				local a = i * 2.4
				S.Wad(i, CFrame.new(w.X + 12 * cos(a), w.Y + 4 + 8.5 * sin(a), w.Z + 16) * CFrame.Angles(i, i * 2, 0), span(i, 5, 11), if i % 2 == 0 then STORM else STORM_DEEP)
			end
		end, function(s, u, dt)
			P = way(s)
			local dx = 15 * 2.1 * cos(2.1 * s + 0.3)
			R = lean(76, 0, -dx / speed) * CFrame.Angles(0, -rad(1.1) * dx, 0)
			for i = 1, n do
				local w = way(s + (64 - 16 * u) / speed)
				local v = w + V(({ -5.5, 6, 0.5 })[i], ({ 1, -1, 6 })[i] + 1.4 * sin(s * 7 + i * 2), ({ 0, 4, 7 })[i])
				pet(i, v, CFrame.Angles(0, PI, 0) * CFrame.Angles(0.5 * sin(s * 5 + i), 0.4 * sin(s * 4), 0.5 * sin(s * 6 + i)))
				grip(i, v, s, 0.75, 6.5)
			end
			for i, q in STRIKES do -- the sea thrown up where each one hit
				local d = s - q[1]
				if d > 0 and d < 0.75 then
					local w = way(q[1] + 0.62)
					local j = 24 + (i - 1) % 3 * 2
					for m = 0, 1 do
						S.Wad(j + m, CFrame.new(q[2] * 52 + (if m == 0 then -9 else 10) * d * 2, 8 + 95 * d - 90 * d * d, w.Z) * CFrame.Angles(3 * d, m, 2 * d), 12 + 16 * d, STORM)
					end
				end
			end
		end, (function()
			local list: { { any } } = { { 0, "CueChase" }, { 0.02, "WingSlam", { Volume = 0.8 } }, { 0.02, "DiveWhoosh", { Volume = 0.7 } }, { 0.4, petCry(1, 0.35, 1) }, { 1.5, petCry(2, 0.35, 1) } }
			for i, q in STRIKES do
				table.insert(list, { q[1], function()
					local w = way(film.T - t0 + 0.62)
					strike(0.85)
					S.Bolt(V(q[2] * 60, 270, w.Z - 14), V(q[2] * 50, 4, w.Z), 3.4)
				end })
				table.insert(list, { q[1] + 0.02, if i % 2 == 1 then "HitThunder1" else "HitThunder2", { Volume = 0.7, Pitch = 1 + 0.05 * (i % 3), For = 2, FadeOut = 1.5 } })
				table.insert(list, { q[1] + 0.03, { 0.7, 0.35 } })
				table.insert(list, { q[1] + 0.3, "WhooshFast", { Volume = 0.5, Pitch = 0.95 + 0.05 * i } })
			end
			return list
		end)())
	end

	-- the hand out of the sea at stage z HZ: its wrist's height after s seconds, with cloud thrown up round the arm
	local HZ = -236
	local function burst(s: number, k: number): CFrame
		local up = out3((s - 0.12) / 0.5) * 1.06 - 0.06 * smooth((s - 0.6) / 0.4)
		for i = 10, 23 do
			local d = clamp(s - 0.1 - 0.05 * rnd(i), 0, 3)
			local a = i * 2.4
			local r = 16 + span(i, 34, 78) * d
			S.Wad(i, CFrame.new(12 + cos(a) * r, -14 + span(i + 20, 80, 170) * d - 95 * d * d, HZ + sin(a) * r) * CFrame.Angles(2 * d + i, i, d), 12 + 22 * clamp(d * 1.6, 0, 1), if i % 2 == 0 then PALE else STORM)
		end
		return CFrame.new(12, -118 * (k / 9) + 150 * (k / 9) * up, HZ)
	end
	local function splash()
		gust(V(12, 2, HZ), V(3, 130, 0), Vector2.new(38, 38), 16, { 18, 62 }, 1.3, 1.6, PALE)
	end
	-- 9. close beside him: he reaches for them, and a hand the size of a hill comes up out of the sea in front of all four
	local function reach(len: number)
		local speed = if calm then 40 else 100
		beat("reach", len, { Pace = 1.3, Mm = { 22, 26 }, Hand = 0.5, Roll = { 5, -3 }, Cam = { rel(-27, 8, 23), rel(-19, 3, 15) }, Look = { rel(5, 4, -24), rel(6, 5, -30) } }, function()
			S.Wads0()
			S.Streaks(0.5)
			x.pose("reachOut", 0.15, out3)
			x.wings("ride")
		end, function(s, u, dt)
			P = V(0, 66 + 5 * u, HZ + 78 + speed * (len - s))
			R = lean(72)
			local w = burst(s, 9)
			-- the palm turns to them and the fingers begin to close
			hand(w * CFrame.Angles(0, PI - rad(20), 0) * CFrame.Angles(-rad(24 * smooth((s - 0.6) / 0.7)), 0, 0), 9, 0.2 + 0.34 * smooth((s - 0.6) / 0.6), 0.12)
			for i = 1, n do
				local v = P + V(({ -3, 4, 1 })[i], ({ 0, -2.5, 5 })[i], ({ -13, -11, -15 })[i])
				pet(i, v, CFrame.Angles(0, PI, 0) * CFrame.Angles(0.4 * sin(s * 5 + i), 0, 0.4 * sin(s * 6 + i)))
				grip(i, v, s, 0.6, 6)
			end
		end, {
			{ 0.1, "HitBoom", { Volume = 0.9 } }, { 0.12, { 1.2, 0.9 } }, { 0.12, "RockDebris", { Volume = 0.6 } }, { 0.3, "MonsterGrowl", { Volume = 0.8, Pitch = 0.85 } },
			{ 0.65, "WhooshBig", { Volume = 0.8, Pitch = 0.8 } }, { 0.14, function()
				strike(0.7)
				splash()
			end }, { len - 0.02, "TimeStop", { Volume = 0.7 } },
		})
	end

	-- 10. slow: fingertips and a paw
	local PAWS = { "LegFR", "ShinFR", "LegFL", "ShinFL", "ArmR", "ArmL", "LegR", "LegL", "WingR", "FinR", "Head" } -- the front paw first
	local function pawOf(m: Model): BasePart?
		for _, name in PAWS do
			local p = m:FindFirstChild(name, true)
			if p and p:IsA("BasePart") then
				return p
			end
		end
		return m.PrimaryPart
	end
	-- x, y, z, width, studs of drift, when it lights up (seconds of the shot)
	local UNDER = if calm -- behind them for the still from the side
		then { { -34, 58, 14, 26, 0, 0 }, { -44, 74, -20, 34, 0, 0 }, { -70, 62, 6, 50, 0, 0 }, { -84, 80, 36, 60, 0, 0 }, { -100, 56, -40, 80, 0, 0 }, { -120, 84, -6, 90, 0, 0 } }
		else { { 9, 50, -44, 26, 3, 0.1 }, { 0, 34, -40, 34, 4, 0.3 }, { 20, 26, -66, 56, 5, 0.16 }, { -14, 34, -84, 60, 5, 0.34 }, { 18, 30, -118, 90, 6, 0.24 }, { -44, 26, -70, 70, 5, 0.06 } }
	local function touch(len: number) -- len = scene seconds; Film's Slow stretches it to about 1.7 real ones
		local at = V(0, 70, 0) -- where the hand is
		local shift, paw, frames = Vector3.zero, Vector3.zero, 0
		local who = math.min(3, n)
		for i = 1, n do -- one that has front paws, when there is one
			if petOf[i] and petOf[i].m:FindFirstChild("LegFR", true) then
				who = i
			end
		end
		beat("touch", len, { Mm = { 44, 50 }, Hand = 0.25, Soft = 0.7, Cam = if calm then { V(13, 74.5, 1.4) } else { V(8, 80, 12), V(7, 78.4, 10.5) }, Look = { V(0.4, 70.8, -1), V(0.4, 70.8, -1.2) }, -- down past the shoulder: the pet's face, the giant hand under it (still wings would hide the player: from the side)
			Grade = night(0.08, -0.3, 0.02) }, function()
			S.Layout("side")
			S.Wads0()
			S.Streaks(0)
			S.Light("still", 0)
			F.Flail = 0
			frames = 0
			x.gaze(function(): Vector3?
				return if petOf[who] then SP * petOf[who].at.Position else nil
			end)
		end, function(s, u, dt)
			-- the body stands where its right hand is at the mark; the first frames measure the pose
			local h = x.limb("RightHand") or x.limb("Right Arm")
			frames += 1
			R = lean(70)
			if h and frames < 8 then
				shift = (SP * CFrame.new(P)):PointToObjectSpace(h.Position)
			end
			P = at - shift + V(0, 0, 0.5 * u)
			local p = petOf[who]
			if p then
				local part = pawOf(p.m)
				if part and frames < 8 then
					paw = SP:PointToObjectSpace(part.Position) - p.at.Position
				end
				local gap = 0.95 - 0.55 * smooth(u / 0.55) + 0.9 * smooth((u - 0.7) / 0.3)
				pet(who, at + V(0, 0.18, -gap) - paw, CFrame.Angles(0, PI, 0) * CFrame.Angles(rad(56), 0, 0)) -- reared up, its paws to the hand
			end
			for i = 1, n do
				if i ~= who then
					pet(i, at + V(-26 - 2 * i, -13 + 2 * i, -20 - 6 * i), CFrame.Angles(0, PI - 0.6, 0))
				end
			end
			for i, q in UNDER do -- cloud below them in three depths, sliding by; lightning glows in it without a sound
				local lit = if calm then 0.35 else math.max(0, 1 - math.abs(s - q[6]) / 0.09)
				S.Puff(i, CFrame.new(q[1] - q[5] * u, q[2], q[3] + 0.6 * q[5] * u) * CFrame.Angles(0, 2 * i + 0.25 * u, 0), q[4], MIDST:Lerp(BOLT, lit))
			end
			hand(CFrame.new(-34, 34, -46) * CFrame.Angles(0, PI - rad(38), 0) * CFrame.Angles(-rad(10 + 10 * u), 0, 0), 3, 0.25 + 0.2 * u, 0.3)
			lamp.CFrame, lampK = SP * CFrame.new(at + V(6, 7, 3)), 0.12
		end, {
			{ 0, "Hush", { For = 1.9, To = 0.04 } }, { 0.06, "Heartbeat", { Volume = 1 } }, { 0.24, "Heartbeat", { Volume = 1 } },
		})
	end

	-- the fist: closes on the pets at `shut`, hits the player at `hit`; G = where the pets are
	local function fist(G: Vector3, s: number, shut: number, hit: number, k: number, yaw: number)
		local c = smooth(s / shut)
		local swing = clamp((s - shut - 0.02) / (hit - shut - 0.02), 0, 1) ^ 2
		local after = smooth((s - hit) / 0.5)
		local cf = CFrame.new(G + V(0, -2 * swing + 5 * after, 19 * swing - 6 * after)) * CFrame.Angles(0, PI - yaw, 0) * CFrame.Angles(-rad(6 + 16 * swing), 0, rad(8) * after)
		hand(cf * CFrame.new(V(0, -5.2, 2.6) * k), k, 0.3 + 0.7 * c, c)
		for i = 1, n do
			local v = G + V(({ -4, 4, 0 })[i], ({ -2, -3, 4 })[i], 3)
			if s < shut then
				pet(i, v, CFrame.Angles(0, PI, 0) * CFrame.Angles(0.3 * sin(s * 20), 0, 0.3 * sin(s * 17 + i)))
				grip(i, v, s * 2, 0.7 + 0.3 * c, 6)
			end
		end
		if s >= hit then -- the hit: the player away, the pets' clouds out between the fingers
			local d = s - hit
			for i = 1, n do
				cloud(i, G + V(({ -10, 6, -2 })[i], -4, 18) + V(({ -34, 26, -8 })[i], -20 - 60 * d, ({ 26, 34, 52 })[i]) * d, CFrame.Angles(5 * d, 7 * d, i))
			end
			for i = 10, 23 do
				local a = i * 2.4
				local side = if i % 7 == 0 then -0.9 else 0.5 + 0.5 * cos(a)
				S.Wad(i, CFrame.new(G + V(side * (14 + 80 * d), sin(a) * (8 + 70 * d), 20 + 50 * d * rnd(i))) * CFrame.Angles(4 * d, i, 0), (5 + 9 * rnd(i)) * (1 - 0.5 * clamp(d, 0, 1)), if i % 2 == 0 then STORM else BOLT)
			end
		end
	end
	local function struck()
		x.hitstop(0.09)
		x.flash(0.75)
		strike(1)
		x.pose("gustHit", 0.05)
		x.wings(nil)
		F.Flail = 1
		x.shed(16)
		if env.stage then
			env.stage.Shockwave(F.Body.Position, BOLT, 22, 0.5, CFrame.Angles(rad(70), 0, rad(20)))
		end
		gust(P, V(-20, 12, 85), Vector2.new(55, 55), 14, { 6, 28 }, 0.9, 2, PALE)
		S.Wads0()
		dropPets()
		if J then
			for i = 1, n do
				J.Form(i, 1)
				J.Shape(i, 1)
				J.Show(i, nil, 1)
			end
		end
	end
	local function flung(P0: Vector3, d: number): Vector3
		return P0 + V(-22, 16 - 74 * d, 74) * d
	end
	-- 11. the hand closes, the swat
	local function swat(len: number)
		local G, P0 = V(0, 62, -8), V(0, 61, 9)
		beat("swat", len, { Pace = 1.55, Mm = 35, Hand = 0.6, Cam = { V(-50, 68, 24), V(-46, 65, 28) }, Look = { V(0, 61, 1), V(-4, 60, 8) } }, function()
			S.Wads0()
			if calm then
				S.Puffs0() -- the still touch's clouds stand before this lens
			end
			S.Light("storm", 0)
			F.Flail = 0.2
			x.pose("shield", 0.12, out3)
		end, function(s, u, dt)
			fist(G, s, 0.16, 0.34, 4.6, rad(20))
			if s < 0.34 then
				P, R = P0, lean(40 - 60 * smooth(s / 0.3))
			else
				local d = s - 0.34
				P, R = flung(P0, d), lean(-30) * CFrame.Angles(9 * d, 2 * d, 5 * d)
			end
		end, {
			{ 0, "TimeResume", { Volume = 0.8 } }, { 0.12, "WhooshFast", { Volume = 0.8, Pitch = 0.8 } }, { 0.14, petCry(1, 0.5, 1.1) }, { 0.34, struck }, { 0.34, "HitBoom", { Volume = 1 } },
			{ 0.34, "Whack", { Volume = 0.9 } }, { 0.35, { 2.4, 0.6 } }, { 0.36, "FeatherFlutter", { Volume = 0.8 } }, { 0.4, "CloudCrackle", { Volume = 0.6 } },
		})
	end

	-- the way down onto the section's plain, in the plain's own space: r = 1 high in the storm, 0 = where each one lands
	local WAY = { [0] = V(300, 400, 40), V(352, 462, 72), V(270, 480, -20), V(372, 392, 10) }
	local DOWN = -WAY[0].Unit
	local DECK = 300 -- how high the storm hangs over the plain (FallStage)
	local BURN = { [0] = 1.15, 1.3, 1.3, 1.3 } -- how big each one's flames are
	local BACK = { [0] = 2.4, 3.6, 3.6, 3.6 } -- and how far behind his middle they begin: his arms, head and shoulders lead them, and the pets' clouds theirs
	local function way(i: number, r: number): Vector3
		return (if i == 0 then site.Player else site.Clouds[i]) + V(0, 2.5, 0) + WAY[i] * r
	end
	-- body i burns at a point of the plain's space, falling along dir: the player face down with his arms before it, the clouds turning
	local function meteor(i: number, v: Vector3, dir: Vector3, s: number, k: number?)
		local at = ground(v)
		fire.Body(i, at, dir, BURN[i], k, BACK[i])
		if i == 0 then
			P, R = at, CFrame.lookAt(Vector3.zero, dir, UP) * CFrame.Angles(0, 0, 0.3 * sin(s * 6))
			blaze.CFrame = SP * CFrame.new(at + V(0, 0, 4))
		else
			cloud(i, at, CFrame.Angles(4 * s + i, 3 * s, 2 * s))
		end
	end
	-- charred rocks that come down with them: where beside his way, how far behind him (of the way), how big
	local BESIDE = { { V(-14, 4, 60), 0.2, 0.8 }, { V(70, -10, -70), -0.12, 1.1 }, { V(-60, 20, -100), 0.1, 0.9 }, { V(130, 10, -150), 0.24, 1.5 }, { V(-90, -20, -190), 0.0, 1.3 }, { V(40, 30, -240), 0.16, 1.8 } }
	local function shower(r: number)
		for j = 1, fire.Rocks do
			local q = BESIDE[j]
			fire.Rock(j, ground(way(0, r + q[2]) + q[1]), DOWN, q[3])
		end
	end
	-- a ring of torn cloud or of dust lumps, wads from..from+count-1: round a point, across `axis`, d seconds old
	local function wreath(from: number, count: number, v: Vector3, axis: Vector3, d: number, radius: number, size: number, life: number, lit: Color3, color: Color3)
		local side = axis:Cross(if math.abs(axis.Y) > 0.9 then Vector3.xAxis else UP).Unit
		local other = axis:Cross(side)
		for j = 0, count - 1 do
			local a = 2 * PI * (j + 0.6 * rnd(from + j)) / count
			local out = radius * (0.12 + 0.88 * out3(d / life)) * span(from + j + 7, 0.7, 1.1)
			local k = size * span(from + j + 3, 0.7, 1.25) * (0.45 + 0.55 * out3(d / 0.3)) * (1 - smooth((d - 0.55 * life) / (0.45 * life)))
			S.Wad(from + j, CFrame.new(v + (side * cos(a) + other * sin(a)) * out) * CFrame.Angles(a + 3 * d, 2 * d + j, a), math.max(k, 0.05), lit:Lerp(color, smooth(d / (0.5 * life))))
		end
	end

	-- 12. down through the clouds, over and over
	local function fall(len: number)
		local speed = if calm then 50 else 165
		beat("fall", len, { Pace = 1.1, Mm = { 26, 30 }, Hand = 0.8, Roll = { -16, 12 }, Cam = { rel(7, 12, 10), rel(-3, 10.5, 13), rel(-9, 9, 8) }, Look = rel(0, -1.5, 0),
			Grade = night(0.06, -0.06, 0.1) }, function()
			S.Sky(nil) -- the section's own for the next shot; from here on the camera looks down
			x.gaze(nil)
			away()
			S.Wads0()
			S.Rain(0)
			S.Layout("fall")
			S.Dark(9999)
			x.pose("flail", 0.1)
			x.wings(nil)
			F.Flail = 1
			local wide = if calm then 24 else 0 -- slow clouds stay out of the way of a still camera
			for i = 1, S.Puffs do
				local a = i * 2.4
				S.Puff(i, CFrame.new(cos(a) * (span(i, 11, 26) + wide), -48 - 24 * i, sin(a) * (span(i, 11, 26) + wide)) * CFrame.Angles(0.2, i, 0.2), span(i + 5, 24, 46), RGB(150, 142, 196))
			end
			for i = 10, 23 do
				local a = i * 1.9
				S.Wad(i, CFrame.new(cos(a) * (span(i, 9, 19) + wide), -40 - 17 * (i - 9), sin(a) * (span(i, 9, 19) + wide)) * CFrame.Angles(i, i, 0), span(i, 3, 8), STORM)
			end
		end, function(s, u, dt)
			P = V(0, -34 - speed * s, 0)
			R = CFrame.Angles(0, 1.1 * s, 0) * CFrame.Angles(rad(-96) + 5.2 * s, 0, 0) * CFrame.Angles(0, 0, 0.8 * sin(3 * s))
			F.Wind = speed * 0.75
			S.Dawn(smooth((u - 0.2) / 0.8)) -- toward the light under the storm
			if u > 0.62 then -- he begins to burn: a flame that stays under the lens, which would see nothing but its sides
				fire.Body(0, P, V(0, -1, 0), 0.25 + 0.3 * smooth((u - 0.62) / 0.3), 0.7 * smooth((u - 0.62) / 0.36), 2.4)
			end
			for i = 1, n do
				local a = i * 2.1 + 0.8 * s
				cloud(i, P + V(cos(a) * 8.5, -5 - 3.5 * i + 1.5 * sin(3 * s + i), sin(a) * 8.5), CFrame.Angles(2 * s + i, 3 * s, s))
			end
		end, {
			{ 0, "FallWind", { Volume = 0.6, Pitch = 1.1 } }, { 0, "ClothRush", { Volume = 0.6 } }, { 0.05, "WhooshLow", { Volume = 0.6 } }, { 0.45, "WhooshFast", { Volume = 0.45 } }, { 0.85, "WhooshFast", { Volume = 0.45, Pitch = 1.1 } },
			{ 0.6 * len, "FireWings", { Volume = 0.5 } },
		})
	end

	-- the storm leaving over the plain's horizon: he looks back at what he has done, then turns away
	local LEAVE = V(-44, -50, -470) -- just past the plain's edge: farther out the haze takes his colour
	local LOOKS_BACK = if x.full then 7.9 else 5.2 -- seconds from the first picture of the plain
	local leaving = 0
	local function goAway(dt: number)
		leaving += dt
		if leaving > 32 then
			return show(A.model, false)
		end
		local gone = math.max(leaving - LOOKS_BACK, 0)
		local v = LEAVE + V(-1.2, -1, -18) * gone
		S.Deck(520 * math.max(leaving - LOOKS_BACK + 1.2, 0) ^ 1.3) -- the storm goes with him
		monster(ground(v + V(0, 4 * math.abs(sin(gone * 1.5)), 0)), rad(8) + rad(4) * sin(gone * 1.5) + rad(140) * (1 - smooth(gone / 1.2)), 12.6)
		A.Step(dt)
	end
	-- the plain under the storm
	local function toPlain() -- out of the storm: the section's plain in its own light
		away()
		dropPets()
		S.Wads0()
		S.Puffs0()
		S.Rain(0)
		S.Streaks(0)
		S.Layout("plain", -1250)
		fire.Cut()
		S.Sky(nil)
		S.Light(nil, 0)
		WakeSets.Visible(true)
		F.Wind = 0
		if env.stage then
			env.stage.Ground() -- its lines of rushing air stand still without wind
		end
	end
	local function burning() -- the last leg begins
		toPlain()
		x.pose("fallBrace", 0.05)
		x.wings("ride")
		x.gaze(nil)
		F.Flail = 0.5
		A.Set({ eyes = 1, mouth = 0, fists = 0.35, dark = 0.35, clench = 0 })
		if J then
			for i = 1, n do
				J.Form(i, 1)
				J.Shape(i, 0) -- the black shapes come back when the dust has gone
			end
		end
	end
	-- 13. out of the storm's belly over the section's plain: the lens goes down with him, past the giant on the horizon, to the ground
	local function pierce(len: number)
		local t0 = T0
		local IN = { [0] = 0.4, 0.16, 0.62, 0.84 } -- when each one comes through
		local SPEED = 0.42 -- of the way in a second
		local function r(i: number, s: number): number
			return (DECK - 2.5) / WAY[i].Y - SPEED * (s - IN[i])
		end
		local EYE = V(112, 190, 128)
		beat("pierce", len, { Mm = { 27, 32 }, Hand = 0.5, Roll = { -5, 3 }, Cam = { ground(EYE), ground(EYE + V(-9, -8, -14)) }, Look = function(): Vector3
			local d = math.max(film.T - t0 - IN[0], 0)
			return SP * ground(way(0, r(0, IN[0] + d - 0.12 * (1 - exp(-d / 0.12)))) + V(0, 4, 0)) -- the lens a little behind him
		end, Grade = { Tint = WHITE, Contrast = 0.05, Saturation = 0.05, In = 0.05 } }, function()
			burning()
		end, function(s, u, dt)
			goAway(dt)
			for i = 0, n do
				meteor(i, way(i, r(i, s)), -WAY[i].Unit, s)
				local d = s - IN[i]
				if d >= 0 and d < 1 then
					wreath(1 + 7 * i, 7, ground(way(i, r(i, IN[i])) - V(0, 14 + 26 * d, 0)), UP, d, 52, 15, 1, if i == 0 then RGB(255, 214, 196) else RGB(206, 180, 255), STORM)
				end
			end
			shower(r(0, s))
		end, (function()
			local list: { { any } } = { { 0, "WhooshBig", { Volume = 0.8 } }, { 0.75, "WhooshBy", { Volume = 0.7, Pitch = 0.8 } }, { 1.1, "WhooshFast", { Volume = 0.6, Pitch = 0.8 } }, { IN[0], "FireWings", { Volume = 0.8 } } }
			for i = 0, n do
				table.insert(list, { IN[i], "HitBoom", { Volume = if i == 0 then 0.9 else 0.5, Pitch = 1.15 - 0.08 * i } })
				table.insert(list, { IN[i], { if i == 0 then 1.4 else 0.7, 0.35 } })
			end
			return list
		end)())
	end

	-- 14. with him all the way down: his face in the fire, the giant on the horizon behind him, then over his back at the ground
	local BEHIND_HIM = { V(17, 25, -15), V(-10, 30, -30), V(36, 14, -14) }
	local AHEAD = { V(-14, -23, -15), V(-27, -13, -36), V(3, -28, -28) } -- the clouds overtake him
	local function chase(len: number)
		local FROM, TO = 0.72, 0.1
		beat("chase", len, { Mm = { 25, 22 }, Hand = 0.85, Roll = { 9, -9 }, Ease = "InOut", Cam = { rel(-9.5, -11, 8), rel(-7, -3, 19), rel(-11, 6.5, 16.5) }, Look = { rel(1, 1.4, 0), rel(2.5, 2.4, 0), rel(1.5, -1.5, -2) } }, function()
			if not x.full then
				burning()
			end
			fire.Cut()
			S.Wads0()
			F.Flail = 1
			F.Wind = 190
		end, function(s, u, dt)
			goAway(dt)
			local r = FROM + (TO - FROM) * u
			meteor(0, way(0, r), DOWN, s)
			local k = smooth((u - 0.15) / 0.7)
			for i = 1, n do
				local w = V(sin(s * 3 + i * 2), sin(s * 4 + i), cos(s * 3.4 + i)) * (if calm then 0 else 1.6)
				meteor(i, way(0, r) + (BEHIND_HIM[i] or BEHIND_HIM[1]):Lerp(AHEAD[i] or AHEAD[1], k) + w, DOWN, s)
			end
			shower(r)
			blazeLight.Brightness = 1
		end, {
			{ 0, "DiveWhoosh", { Volume = 0.8 } }, { 0.05, "ClothRush", { Volume = 0.6 } }, { 0.5 * len, "WhooshFast", { Volume = 0.7, Pitch = 0.75 } }, { 0.8 * len, "WhooshLow", { Volume = 0.6, Pitch = 1.2 } },
			{ 0.3, "RiserShort", { Volume = 0.6, Land = len - 0.3 + 1.1 } }, { 0.1, { 0.5, 1.2 } },
		})
	end

	-- 15. from the grass at the plain's edge: they come in over the lens, the clouds hit first, one after another, he last (the cut)
	local function strikes(len: number)
		local HIT = { [0] = len + 0.01, 0.46 * len, 0.62 * len, 0.79 * len }
		local SPEED = 0.42
		beat("ground", len, { Mm = { 24, 26 }, Hand = 0.7, Roll = { 4, -2 }, Ease = "In", Cam = { ground(V(-47, 5, 67)), ground(V(-45, 5.6, 63)) }, Look = { ground(V(46, 52, 10)), ground(V(18, 24, 6)), ground(V(3, 9, 4)) } }, function()
			fire.Cut()
			S.Wads0()
			F.Wind = 0
			if env.stage then
				env.stage.Ground() -- its lines of rushing air stand still without wind
			end
		end, function(s, u, dt)
			goAway(dt)
			for i = 0, n do
				local d = s - HIT[i]
				if d < 0 then
					meteor(i, way(i, -SPEED * d), -WAY[i].Unit, s)
				else -- down: its fire stands up where it hit
					meteor(i, way(i, 0), V(0, -1, 0), s, (0.5 + 1.1 * out3(d / 0.12)) * (1 - 0.6 * smooth(d / 0.6)), -2)
					wreath(1 + 9 * (i - 1), 9, ground(way(i, 0) + V(0, 3 + 20 * d, 0)), UP, d, 27, 8, 0.9, RGB(190, 150, 255), DIRT)
				end
			end
			shower(-SPEED * (s - HIT[0]) + 0.12)
			blazeLight.Brightness = 0.7 + 0.7 * u * u
		end, (function()
			local list: { { any } } = { { 0, "FallWind", { Stop = true, FadeOut = 0.4 } }, { 0, "WhooshBig", { Volume = 0.9, Land = len } } }
			for i = 1, n do
				table.insert(list, { HIT[i], "HitBoom", { Volume = 0.75, Pitch = 1.2 - 0.07 * i } })
				table.insert(list, { HIT[i], { 1.2 + 0.2 * i, 0.3 } })
				table.insert(list, { HIT[i], function()
					x.flash(0.22)
				end })
			end
			return list
		end)())
	end

	-- 16. his own crash, from farther out: a pillar of fire, the shock ring, clods and a wall of dust over the lens, then nothing to hear
	local hitT = 0 -- scene seconds since the crash, over the last two beats
	local function stones()
		for _, r in clods do
			local q = V(1, 1.5, 2) + r.v * hitT - V(0, 62 * hitT * hitT, 0)
			r.p.CFrame = SP * (if q.Y < 0 and hitT > 0.3 then CFrame.new(0, -4000, 0) else CFrame.new(ground(q)) * CFrame.Angles(r.w.X * hitT, r.w.Y * hitT, r.w.Z * hitT))
		end
	end
	-- what still burns round the crater when the dust has gone; out before the pick
	local EMBERS = { [0] = V(-15, 3.4, -9), V(20, 3.6, -13), V(-17, 3.2, 12), V(6, 3.8, -17) }
	local function embers(k: number)
		for i = 0, n do
			if k > 0.02 then
				fire.Body(i, ground(EMBERS[i]), V(0, -1, 0), 0.42 * k * span(i + 50, 0.7, 1.2), k)
			end
		end
		if k <= 0.02 then
			fire.Off()
		end
		blazeLight.Brightness = 0.6 * k
	end
	local function crash()
		WakeSets.Crater(true)
		fire.Cut()
		plume()
		x.land()
		x.pose("kneel", 0.01)
		x.wings("ride")
		F.Flail = 0
		x.hitstop(0.07)
		x.flash(0.9)
		x.shed(14)
		if env.stage then
			local c = x.set * V(2, 3, 2)
			env.stage.Shockwave(c, WHITE:Lerp(site.Cover[3], 0.4), 70, 0.8)
			env.stage.Shockwave(c + UP * 2, EMBER, 40, 0.5)
			env.stage.Dust(c, DUST, 30, 24)
		end
		for i = 1, n do
			if J then
				J.Bounce(i)
				J.Show(i)
			end
		end
	end
	local function impact(len: number)
		beat("impact", len, { Pace = 1.45, Mm = { 25, 22 }, Hand = 0.6, Ease = "Out", Cam = { ground(V(-31, 15, 84)), ground(V(-36, 22, 98)) }, Look = { ground(V(-6, 16, 0)), ground(V(-9, 24, 0)) } }, function()
			S.Wads0()
			crash()
			hitT = 0
		end, function(s, u, dt)
			F.Body = nil
			hitT = s
			goAway(dt)
			stones()
			-- a ball of fire bursts out of the hole, tongues of the four fires stand out of it; it burns out from its outside in and comes
			-- apart into lumps of smoke that break out of it on every side; the ground's own dust runs out over the grass
			local grown = out3(s / 0.4)
			local k = out3(s / 0.16) * (1 - smooth((s - 0.55) / 0.6))
			if k > 0.02 then
				fire.Body(0, ground(V(1, 0, 3)), V(0, -1, 0), 1.3 + 1.5 * grown, k, 0)
				for i = 1, n do
					local a = rad(({ -62, 58, 175 })[i])
					local lean = V(0.9 * sin(a), 1, 0.9 * cos(a)).Unit
					fire.Body(i, ground(V(1 + 6 * sin(a), 0, 3 + 6 * cos(a))), -lean, 1.1 + 1.1 * grown, k * 0.9, 0)
				end
			else
				fire.Off()
			end
			local size, left = 0.6 + 2.3 * grown + 0.35 * s, 1 - smooth((s - 0.66) / 0.5)
			local heart = -2 + 7 * size + 7 * smooth((s - 0.3) / 1.2) -- its middle: that is where it shrinks to
			fire.Blast(ground(V(1, heart - 7 * size * left, 3)), size * left, if s < 0.2 then 1 elseif s < 0.55 then 2 elseif left > 0.02 then 3 else 0, 0.4 * s)
			wreath(1, 16, ground(V(1, 3, 3)), UP, s, 52, 8.5, 1.5, EMBER, DIRT)
			if s > 0.5 then
				local c = ground(V(1, heart + 16 * smooth((s - 0.5) / 1.1), 3))
				wreath(17, 7, c, UP, s - 0.5, 30, 19, 1.7, EMBER, SMOKE)
				wreath(24, 7, c, Vector3.zAxis, s - 0.5, 28, 17, 1.7, EMBER, SMOKE)
			end
			blaze.CFrame = SP * CFrame.new(ground(V(1, 12, 6)))
			blazeLight.Brightness = 1.4 * k
			x.cover(smooth((s - len + 0.5) / 0.4), DUST)
		end, {
			{ 0, "HitCrater", { Volume = 1 } }, { 0, "LandingBoom", { Volume = 0.6 } }, { 0.01, { 3, 1.1 } }, { 0.12, "RockDebris", { Volume = 0.8 } }, { 0.35, "WhooshBig", { Volume = 0.6, Pitch = 0.75 } },
			{ len - 0.1, "Hush", { For = 0.75, To = 0.05 } },
		})
	end

	-- 17. the dust goes; down over the crater to the player and the three clouds: this shot's last picture is the pick's
	local function after(len: number, quick: boolean)
		local mid = (site.Clouds[1] + site.Clouds[2] + site.Clouds[3]) / 3 + V(0, 2, 0)
		beat("after", len, { Mm = { 24, 12 / math.tan(rad(site.Fov) / 2) }, Hand = 0, Ease = if quick then "InOut" else "Move",
			Cam = if quick then { ground(V(-24, 26, 52)), ground(V(-6, 9, 28)), ground(site.Pick) } else { ground(V(-50, 60, 112)), ground(V(-26, 26, 58)), ground(V(-5, 6.5, 27)), ground(site.Pick) },
			Look = { ground(V(-14, 12, -200)), ground(V(-2, 5, -40)), ground(site.PickAim) }, Grade = { Tint = WHITE, In = 0.3 } }, function()
			smoulder(true)
			WakeSets.Crater(true)
			S.Wads0()
			fire.Off(true)
			fire.Cut()
			blaze.CFrame = SP * CFrame.new(ground(V(1, 8, 0)))
		end, function(s, u, dt)
			F.Body = nil
			hitT = beats[#beats - 1].len + s
			goAway(dt)
			stones()
			embers(1 - smooth((u - 0.45) / 0.4))
			x.cover(1 - smooth(s / 0.45), DUST)
			if J then
				for i = 1, n do
					J.Shape(i, smooth((s - 0.45) / 0.4))
				end
			end
		end, {
			{ if quick then 0.25 else 0.7, "CueAftermath" }, { if quick then 0.4 else 1, "HitThunder2", { Volume = 0.22, Pitch = 0.8 } }, { if quick then 0.4 else 1, function()
				S.Bolt(ground(V(-150, 300, -600)), ground(V(-120, 0, -600)), 5)
			end }, { len * 0.42, function()
				x.gaze(function(): Vector3?
					return x.set * mid
				end)
			end }, { len * 0.5, function()
				x.pose("stand", 0.55, smooth)
				x.wings("idle")
				x.face(mid, 0.5)
			end }, { len * 0.52, "ClothRush", { Volume = 0.25 } }, { len * 0.75, "CloudCrackle", { Volume = 0.35 } },
		})
	end

	-- the short cut's own two beats ---------------------------------------------------------------------------------------------
	local function giantShort(len: number) -- one flash shows him, then the roar
		local ROAR = 1.75
		beat("giant", len, { Pace = 1.15, Mm = { 24, 22 }, Hand = 0.35, Cam = { rel(9, -3.5, 19), rel(19, -2, 34), rel(20, 2, 40) }, Look = { V(0, 62, -200), V(0, 126, -290), V(0, 104, -230) },
			Grade = night(0.04, -0.1, 0.05) }, function()
			S.Layout("arena", 0)
			S.Dark(9999)
			S.Swell(0.6)
			S.Light("dread", 0)
			S.Rain(1)
			hide()
			x.pose("sputter", 0.1)
			x.wings("hover")
			F.Flail = 0.1
			x.gaze(function(): Vector3?
				return SP * FACE
			end)
		end, function(s, u, dt)
			P = V(0, 60 + 0.4 * sin(s * 2), 0)
			rise(s, 1.6)
			local d = s - ROAR
			if d > 0 then
				roarRing(d, 1)
			end
			R = lean(if d > 0 then -14 * smooth(d / 0.3) else 4)
			fly(HUDDLE, s, { BLOWN[1], V(44, 5, -4), BLOWN[3] }, out3(d / 0.9)) -- this camera stands farther out
		end, (function()
			local list = roarCues(ROAR)
			for _, c in { { 0, "BedStorm", { FadeIn = 0.2 } }, { 0, "CueDread" }, { 0.05, "RainLoop", { Volume = 0.4 } }, { 0.5, eyes }, { 0.5, "HitBraam", { Volume = 0.8, For = 2, FadeOut = 1.5 } }, { 0.52, "HitThunder1", { Volume = 0.8, For = 2, FadeOut = 1.5 } }, { 0.52, { 0.5, 0.5 } },
				{ 1, whole }, { 1, "HitThunder2", { Volume = 1, For = 2, FadeOut = 1.5 } }, { 1.01, { 0.8, 0.5 } }, { 0.3, "RiserShort", { Volume = 0.6, Land = ROAR - 0.3 } }, { ROAR - 0.35, "Hush", { For = 0.7, To = 0.06 } }, { 1.3, "MonsterBreath", { Volume = 0.8, Over = true } }, { 1.35, function()
					A.Set({ mouth = 0.12, fists = 0.55 })
				end } } :: { { any } } do
				table.insert(list, c)
			end
			return list
		end)())
	end
	local function swatShort(len: number) -- out of the sea, shut, the swat, in one shot
		local G, P0 = V(0, 66, -226), V(0, 65, -205)
		local HIT = 0.98
		beat("swat", len, { Pace = 1.15, Mm = { 24, 27 }, Hand = 0.6, Cam = { V(-60, 75, -166), V(-44, 67, -188) }, Look = { V(2, 60, -203), V(-2, 63, -206) } }, function()
			S.Layout("side")
			S.Tone(PALE)
			S.Wads0()
			S.Push(0)
			S.Streaks(0)
			away()
			x.pose("reachOut", 0.1, out3)
			F.Flail = 0.3
		end, function(s, u, dt)
			local k = 5.4
			if s < 0.62 then
				local w = burst(s, k)
				P, R = P0 + V(0, 0, 80 * (1 - out3(s / 0.6))), lean(66)
				hand(w * CFrame.Angles(0, PI - rad(20), 0), k, 0.1 + 0.2 * smooth(s / 0.6), 0)
				for i = 1, n do
					local v = G + V(({ -4, 4, 0 })[i], ({ -2, -3, 4 })[i], 3 + 60 * (1 - out3(s / 0.6)))
					pet(i, v, CFrame.Angles(0, PI, 0))
					grip(i, v, s, 0.6, 6)
				end
			else
				local d = s - 0.62
				fist(G, d, 0.18, HIT - 0.62, k, rad(20))
				if s < HIT then
					P, R = P0, lean(40 - 60 * smooth(d / 0.3))
				else
					P, R = flung(P0, s - HIT), lean(-30) * CFrame.Angles(9 * (s - HIT), 2 * (s - HIT), 5 * (s - HIT))
				end
			end
		end, {
			{ 0.05, "HitBoom", { Volume = 0.8 } }, { 0.1, splash }, { 0.1, { 1.1, 0.6 } }, { 0.2, petCry(1, 0.45, 1) }, { 0.6, "WhooshFast", { Volume = 0.8, Pitch = 0.8 } }, { 0.75, function()
				x.pose("shield", 0.12, out3)
			end }, { HIT, struck }, { HIT, "HitBoom", { Volume = 1, Pitch = 1.1 } }, { HIT, "Whack", { Volume = 0.9 } }, { HIT + 0.01, { 2.4, 0.6 } }, { HIT + 0.05, "FeatherFlutter", { Volume = 0.7 } },
			{ 0.35, function()
				S.Sky(nil) -- a new sky needs 1.3 s to colour the haze; the walls hide it here
			end },
		})
	end

	-- the cut --------------------------------------------------------------------------------------------------------------------
	local slow: { any }? = nil
	if x.full then
		crane(2.8)
		side(1.9)
		shadow(1.9)
		face(1.3)
		giant(3.3)
		roar(1.5)
		drag(1.5)
		dive(3)
		reach(1.3)
		slow = { { At = T0, Speed = 0.2, For = 1.8, In = 0.12, Out = 0.2 } }
		touch(if calm then 2 else 0.552) -- 2.12 real seconds; Reduced Motion has no slow motion
		swat(0.8)
		fall(1.5)
		pierce(1.9)
		chase(2.1)
		strikes(1.3)
		impact(1.7)
		after(3, false)
	else
		giantShort(3.1)
		swatShort(1.6)
		chase(1.7)
		strikes(1.15)
		impact(1.4)
		after(2.3, true)
	end
	film = Film.new({ Space = SP, Length = T0, Calm = calm, Shots = shots, Slow = slow, Cues = cues, Sfx = sfx, Shake = x.shake })
	F.Film, F.Length = film, T0
	F.Real = film:Seconds() -- on the clock

	-- the frame ------------------------------------------------------------------------------------------------------------------
	local at, lastT = 0, 0
	function F.Step(dt: number): number
		film:Step(dt)
		local i = film:Shot()
		if i ~= at then
			at = i
			beats[i].enter()
		end
		local b = beats[i]
		local s = film.T - b.at
		local d = film.T - lastT
		lastT = film.T
		b.step(s, clamp(s / b.len, 0, 1), d)
		if F.Body then
			F.Body = SP * CFrame.new(P) * R
		end
		if A.model.Parent and i < #beats - 2 then
			A.Step(d)
		end
		if lampK > 0 then
			lampK = if lampK < 0.02 then 0 else lampK * exp(-dt * 5)
			lampLight.Brightness = 5 * lampK
		end
		local cam = workspace.CurrentCamera
		S.Step(dt, if cam then cam.CFrame else nil)
		fire.Step(d)
		return d
	end
	function F.View(): (CFrame, number)
		return film:View()
	end
	function F.Done(): boolean
		return film.T >= film.Length - 1e-3
	end
	function F.Settle()
		film:Jump(film.Length)
		toPlain()
		leaving = math.max(leaving, LOOKS_BACK + 2.4) -- goAway goes on from here: the storm is on its way already
		S.Deck(9999)
		sfx("GlideWind", { Stop = true, FadeOut = 0.35 }) -- loops whose own ends the jump passed over
		sfx("FallWind", { Stop = true, FadeOut = 0.35 })
		fire.Off(true)
		blazeLight.Brightness = 0
		for _, r in clods do
			r.p.CFrame = SP * CFrame.new(0, -4000, 0)
		end
		S.Shade(nil, 0)
		WakeSets.Crater(true)
		F.Body, F.Flail = nil, 0
		x.land()
		x.pose("stand", 0.01)
		x.wings("idle")
		x.cover(0, WHITE)
		if J then
			for i = 1, n do
				J.Shape(i, 1)
				J.Settle(i)
				J.Show(i)
			end
		end
		A.Set({ eyes = 1, mouth = 0, fists = 0.35, dark = 0.35, clench = 0, swing = 0 })
		smoulder(true)
	end
	function F.Leave()
		film:Stop()
		x.cover(0, WHITE)
		S.Wads0()
		S.Bolts0()
		if H then
			H.Destroy()
			H = nil
		end
	end
	function F.Idle(dt: number)
		goAway(dt)
	end
	function F.Calm() -- the pick is made: no more smoke
		smoulder(false)
	end
	local gone = false
	function F.Destroy()
		if gone then
			return
		end
		gone = true
		film:Stop()
		dropPets()
		S.Destroy()
		fire.Destroy()
		A.Destroy()
		if H then
			H.Destroy()
			H = nil
		end
		rig:Destroy()
	end
	-- Studio: the running film's shot list for tools/film_sheet.py (name, start, length, all scene seconds)
	local list = {}
	for _, b in beats do
		table.insert(list, string.format("%s:%.3f:%.3f", b.name, b.at, b.len))
	end
	Players.LocalPlayer:SetAttribute("QAFilmShots", table.concat(list, " "))
	return F
end

return M
