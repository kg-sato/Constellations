--!strict
-- FallFilm (2026-12-21, docs/FILM_PLAN.md film 1; remade 2026-12-27, owner: "The boss/ big cloud cutscene just has never really looked refined
-- but the asteroid to reveal part all is fine. Can we remove the boss part and replace it with something else that makes us land like
-- asteroids with pets?"): what a player sees from the end of the wings' power to the pick. Two halves:
--   the way in   he falls, his three pets dive after him, one press, all four catch fire (Pets/FallOpenings, two ways that take turns)
--   the way out  down to the section's plain as burning stars, the crash in blocks and layers (Pets/Meteors), the quiet: he gets up, and
--                three clouds lie round him (three endings: the one below and Pets/FallEndings)
-- Whole about 13 s; short 6 s (the 2nd landing, a chase pet); every other landing the way out alone, 3 s. Colours: Pets/FallLooks.
-- Reduced Motion always has the first of each. F.Opening, F.Ending = which ones it is.
-- Each beat owns one shot (Cine/Film): its camera, its sounds and shakes, and a Step that places everybody from the scene's own clock, so
-- slow motion slows them all. WakeReveal owns the character, the poses, the screen and the pick.
--   New(x) -> F           x = WakeReveal's hands (see the type), builds the set
--   F.Length              scene seconds;  F.Real = on the clock
--   F.Step(dt) -> number  once a frame; returns the scene time that passed. F.Body = the character's CFrame in the world, nil once
--                         it is on the ground (WakeReveal's own ground pose takes over); F.Wind = how fast the air rushes up past it;
--                         F.Flail = how hard the limbs flutter, 0..1;  F.Breath = how hard he breathes on the ground, 0..1
--   F.View() -> CFrame, fov;  F.Done();  F.Light = the light its first shot is in, for the clouds that open it
--   F.Settle()            a skip: the crater, the clouds and the player as the last shot leaves them
--   F.Leave()             the pick begins: the lens and the colours go back; the clouds drift off over the horizon in F.Idle(dt)
--   F.Calm()              the pick is made: the three clouds stop smoking, the light is free for the reveal
--   F.Destroy()
-- Stage space (FallStage): 700 studs over the crash plain (WakeSets); -Z ahead. ground(v) = a plain point in stage space.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local PetsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("PetsConfig") :: ModuleScript) :: any
local Client = (script.Parent :: Instance).Parent :: Instance
local Film = require(Client:WaitForChild("Cine"):WaitForChild("Film") :: ModuleScript) :: any
local function here(name: string): any
	return require((script.Parent :: Instance):WaitForChild(name, 10) :: ModuleScript) :: any
end
local FallStage = here("FallStage")
local FallLooks = here("FallLooks")
local FallPoses = here("FallPoses")
local CutsceneArt = here("CutsceneArt")
local WakeSets = here("WakeSets")
local BlockFx = here("BlockFx")
local Meteors = here("Meteors")

local M = {}

export type Hands = {
	env: any, set: CFrame, calm: boolean, full: boolean, crashOnly: boolean?, J: any?, -- crashOnly: the way out alone
	slots: { any }, site: any, rarityOf: (number) -> (string, any),
	zone: number, wing: number, landing: number, -- the section he fell in, his wings' tier, how many landings he has had there
	pose: (any, number, ((number) -> number)?) -> (), -- a name of Flight/BodyPose or a pose
	wings: (string?) -> (), sfx: (string, any?) -> (), shake: (number, number) -> (),
	hitstop: (number) -> (), flash: (number) -> (), shed: (number) -> (), gaze: ((() -> Vector3?)?) -> (), limb: (string) -> BasePart?,
	land: () -> (), -- the character is on the ground at the site's Player spot from here on (WakeReveal's ground mode)
	face: (Vector3, number) -> (), -- it turns to a set point
	qte: (number, UDim2) -> any?, -- a ring closes in this many real seconds at this place of the screen (UI/QteUI): its Grade is set once it is done
}

local UP, WHITE = Vector3.yAxis, Color3.new(1, 1, 1)
local RGB = Color3.fromRGB
local rad, sin, cos, exp, clamp, PI = math.rad, math.sin, math.cos, math.exp, math.clamp, math.pi
local HIGH = FallStage.HIGH
local AWAY = CFrame.new(0, 4000, 4000) -- as BlockFx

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

local function newest(name: string): any -- looked up for every film: a test puts a newer one in (tools/film_lab.py)
	return require((script.Parent :: Instance):FindFirstChild(name) :: ModuleScript) :: any
end

function M.New(x: Hands): any
	local FallOpenings, FallEndings = newest("FallOpenings"), newest("FallEndings")
	local env, calm, J, sfx = x.env, x.calm, x.J, x.sfx
	local SP = x.set * CFrame.new(0, HIGH, 0)
	local look = FallLooks.Of(x.zone)
	local STORM, DEEP, PALE, CALM = look.storm :: Color3, look.deep :: Color3, look.pale :: Color3, look.calm :: Color3
	local S = FallStage.New(SP, calm, look)
	local B = BlockFx.New(SP, calm)
	S.Sky(look.sky) -- its pictures take a third of a second to come: under the clouds that open the film
	local F: any = { Body = SP * CFrame.new(0, 60, 0), Wind = 0, Flail = 0, Breath = 0, Light = (if x.crashOnly then PALE else CALM):Lerp(WHITE, 0.3) }
	local film: any = nil
	local site = x.site
	local function ground(v: Vector3): Vector3
		return Vector3.new(v.X, v.Y - HIGH, v.Z)
	end

	-- the character in stage space: me.P where he is, me.R how he lies; rel() = a world point that travels with him
	local me = { P = V(0, 60, 0), R = CFrame.identity }
	local function rel(a: number, b: number, c: number): () -> Vector3
		local v = V(a, b, c)
		return function(): Vector3
			return SP * (me.P + v)
		end
	end
	local function lean(deg: number, roll: number?, yaw: number?): CFrame -- tipped forward, banked
		return CFrame.Angles(0, yaw or 0, 0) * CFrame.Angles(0, 0, roll or 0) * CFrame.Angles(-rad(deg), 0, 0)
	end
	-- where a hand of his is, in stage space: measured on the body as it is posed now
	local function handAt(side: string): Vector3
		local h = x.limb(side .. "Hand") or x.limb(side .. " Arm")
		local v = if h then (F.Body :: CFrame):PointToObjectSpace(h.Position) else V(if side == "Left" then -1 else 1, 1, -1)
		return CFrame.new(me.P) * me.R * v
	end

	-- the cast --------------------------------------------------------------------------------------------------------------------
	local rig = Instance.new("Folder")
	rig.Name = "FallFilm"
	rig.Parent = workspace
	local petOf: { { m: Model, at: CFrame, mid: number, tall: number } } = {}
	local pvc = env.pvc
	for i, s in x.slots do
		local size = tonumber(PetsConfig.Footprint[s.SpeciesId]) or 4.4
		local d = { SpeciesId = s.SpeciesId, Rarity = (x.rarityOf(tonumber(s.Tier) or 1)), SizeTier = "Normal", Scale = clamp(4.6 / size, 0.4, 1.4) }
		local ok, m = pcall(function()
			return pvc.SpawnAerialPet(d, SP * CFrame.new(me.P), 0, { Walk = true, GroundY = SP.Y - 900 })
		end)
		if ok and m then
			pcall(pvc.SetRevealAir, m, true)
			local _, ext = m:GetBoundingBox()
			petOf[i] = { m = m, at = CFrame.new(me.P), mid = 1.2 + 0.45 * ext.Y, tall = ext.Y } -- an airborne pet hangs 1.2 over its pivot
		end
	end
	local function pet(i: number, v: Vector3, r: CFrame?) -- v = its middle
		local p = petOf[i]
		if p then
			p.at = CFrame.new(v) * (r or CFrame.identity)
			pvc.MoveRevealPet(p.m, SP * p.at * CFrame.new(0, -p.mid, 0), true)
		end
	end
	local function hidePets(from: number?) -- out of the picture for now
		for i = from or 1, #petOf do
			local p = petOf[i]
			if p.at.Y < 3000 then
				p.at = AWAY
				pvc.MoveRevealPet(p.m, SP * AWAY, true)
			end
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
			B.Keep(i, v, 5)
		end
	end
	local n = #x.slots
	-- no smoke through or before him, the clouds and the pets
	local function keepClouds()
		for i = 1, n do
			B.Keep(i, if J then SP:PointToObjectSpace(J.CoreAt(i)) else nil, 5)
		end
	end
	local function keepBodies()
		local root = x.limb("HumanoidRootPart")
		B.Keep(0, if F.Body then SP:PointToObjectSpace(F.Body.Position) elseif root then SP:PointToObjectSpace(root.Position) else nil, 4.5)
		for i = 1, n do
			local p = petOf[i]
			B.Keep(n + i, if p then p.at.Position else nil, if p then math.max(0.6 * p.tall, 3) else 0)
		end
	end
	-- the pets round the player: loose, blown away
	local WIDE = { V(-9, 2.5, -8), V(10.5, -2, -3), V(-3, 6.5, 9) }
	local BLOWN = { V(-12.5, 3.5, 9), V(20, 4, 3), V(-15, 10.6, 5) }
	local heading = CFrame.identity -- the way he and they fly: turned round for the shot that looks back over them
	local function fly(form: { Vector3 }, T: number, form2: { Vector3 }?, k: number?, turned: number?)
		for i = 1, n do
			local v = form[i] or form[1]
			if form2 then
				v = v:Lerp(form2[i] or form2[1], k or 0)
			end
			local w = if calm then 0 else 1
			pet(i, me.P + heading * v + V(0.5 * sin(T * 1.3 + i * 2), 0.8 * sin(T * 1.9 + i * 2.4), 0.6 * sin(T * 1.1 + i)) * w,
				heading * CFrame.Angles(rad(6) * sin(T * 2 + i), turned or 0, rad(10) * sin(T * 1.5 + i * 1.7) * w))
		end
	end
	-- cloud that rolls round a pet: three lumps of it turning, closer and closer (k 0..1)
	local function grip(i: number, v: Vector3, T: number, k: number, size: number, color: Color3, other: Color3)
		for j = 1, 3 do
			local a = T * 7 + j * 2 * PI / 3 + i
			local r = size * (1.5 - 0.95 * k)
			S.Wad(3 * (i - 1) + j, CFrame.new(v + V(cos(a) * r, 0.5 * r * sin(a * 1.3) - 0.25 * size, sin(a) * r)) * CFrame.Angles(a, a * 0.7, 0), math.max(size * k, 0.05), if j == 2 then other else color)
		end
	end

	-- light that is not the sky's: a lamp on the actors, the fire's on the ground. There from the start: a light switched on this far
	-- from the hub takes seconds to come
	local function lampAt(color: Color3, range: number): (Part, PointLight)
		local p = Instance.new("Part")
		p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
		p.Size, p.Transparency, p.CFrame = Vector3.one, 1, SP * AWAY
		p.Parent = rig
		local l = Instance.new("PointLight")
		l.Color, l.Range, l.Brightness, l.Shadows = color, range, 0, false
		l.Parent = p
		return p, l
	end
	local lamp, lampLight = lampAt(look.bolt, 34)
	local blaze, blazeLight = lampAt(RGB(255, 168, 88), 60)
	local lampK, lampHold = 0, 0 -- flares up and dies away; lampHold = what it stays at
	local function strike(k: number) -- lightning: the sky, the set and the actors
		S.Flash(k)
		if not calm then
			lampK = math.max(lampK, k)
		end
	end
	local fire = Meteors.New(SP, n, calm, B)

	-- what comes down the sky in this section
	local throws: { any } = {}
	for i = 1, 9 do
		local t = look.throw
		local src, off = CutsceneArt.FilmCloud(t[1])
		if src then
			local q: any = { size = src.Size, off = off, k = 0, parts = {} }
			local function add(from: BasePart, neon: boolean, color: Color3)
				local p = from:Clone()
				if neon then
					p.Material = Enum.Material.Neon
				end
				p.Color = if neon and color ~= WHITE then BlockFx.Glow(color) else color
				p.CFrame = SP * AWAY
				p.Parent = rig
				table.insert(q.parts, { p = p, size = from.Size })
			end
			add(src, t.glow == true, t[3][(i - 1) % #t[3] + 1])
			local heart = if t.heart then CutsceneArt.FilmCloud(t.heart) else nil
			if heart then
				add(heart, true, t.tint)
			end
			throws[i] = q
		end
	end
	local function throw(i: number, v: Vector3, turn: CFrame, k: number) -- k = 1 as big as FallLooks says
		local q = throws[i]
		if q then
			k *= look.throw[2]
			for _, e in q.parts do
				if k ~= q.k then
					e.p.Size = e.size * k
				end
				e.p.CFrame = SP * CFrame.new(v) * turn * CFrame.new(q.off * k)
			end
			q.k = k
		end
	end
	local function throws0()
		for _, q in throws do
			for _, e in q.parts do
				e.p.CFrame = SP * AWAY
			end
		end
	end
	-- one of them breaks: its own colour in crumbs
	local function shatter(i: number, v: Vector3, vel: Vector3)
		local q = throws[i]
		if not q then
			return
		end
		for _, e in q.parts do
			e.p.CFrame = SP * AWAY
		end
		local tone = { cold = { look.throw[3][(i - 1) % #look.throw[3] + 1], PALE } }
		for j = 1, if calm then 6 else 14 do
			local d = V(span(j + i, -1, 1), span(2 * j + i, -0.6, 1), span(3 * j + i, -1, 1))
			B.Add("Bit", { v = v + 2 * d, vel = vel + 46 * d, drag = 1, fall = 50, size = { span(j, 1.4, 3), 2.2, 0.1 }, life = span(j + 4, 0.5, 0.9), tone = tone, spin = 1 })
		end
		B.Star(v, 16, 0.2)
	end
	-- drops that jump off him: fright, effort
	local SWEAT = { cold = { RGB(214, 244, 255), RGB(150, 214, 255) } }
	local function sweat(count: number)
		local h = x.limb("Head")
		local v = if h then SP:PointToObjectSpace(h.Position) else me.P
		for j = 1, count do
			local a = 2 * PI * j / count + 0.4
			B.Add("Bit", { v = v + V(1.1 * cos(a), 0.9, 1.1 * sin(a)), vel = V(9 * cos(a), 13, 9 * sin(a)), fall = 40, size = { 0.5, 0.42, 0.1 }, grow = 0.2, life = 0.62, tone = SWEAT, near = true })
		end
	end
	local CLOUD, DARK = { cold = { PALE, STORM } }, { cold = { STORM, DEEP } }
	-- a ring of light that flies outward, `tilt` = how it stands
	local function ring(v: Vector3, radius: number, seconds: number, tilt: CFrame, color: Color3)
		if env.stage then
			env.stage.Shockwave(SP * v, color, radius, seconds, tilt)
		end
	end

	-- the beats --------------------------------------------------------------------------------------------------------------------
	local shots: { any }, cues: { any }, beats: { any } = {}, {}, {}
	local T0 = 0
	local function lay(t0: number, list: { { any } }) -- { seconds after t0, sound key | function | shake { amount, seconds }, sound options }
		for _, c in list do
			local e: any = { At = t0 + c[1] }
			if type(c[2]) == "string" then
				e.Sfx, e.Opts = c[2], c[3]
			elseif type(c[2]) == "table" then
				e.Shake = c[2]
			else
				e.Do = c[2]
			end
			table.insert(cues, e)
		end
	end
	-- a beat of `real` seconds. shot.Pace = how many of them a scene second takes (slow motion); s below = scene seconds of the beat
	local function beat(name: string, real: number, shot: any, enter: () -> (), step: (s: number, u: number, dt: number) -> (), list: { { any } })
		local len = real / (shot.Pace or 1)
		shot.At = T0
		table.insert(shots, shot)
		table.insert(beats, { name = name, at = T0, len = len, enter = enter, step = step, press = shot.Press })
		lay(T0, list)
		T0 += len
	end
	local function more(list: { { any } }) -- more of them in the beat laid last
		lay(beats[#beats].at, list)
	end
	local function clock(t0: number): number -- seconds into the beat that began at t0, for cameras
		return math.max(film.T - t0, 0)
	end
	local function petCry(k: number, volume: number, pitch: number): () -> ()
		return function()
			sfx("PetYelp", { Volume = volume, Pitch = pitch + 0.12 * k })
		end
	end

	-- the press: a ring closes in `seconds`; both answers take the same time and lead to the same landing
	local asked: any = nil
	local function ask(seconds: number, at: UDim2)
		asked = x.qte(seconds, at)
	end
	local function won(): boolean
		local force = if RunService:IsStudio() then Players.LocalPlayer:GetAttribute("QAFallQte") else nil
		local grade = force or (asked and asked.Grade)
		return grade == "Perfect" or grade == "Good"
	end

	-- the pets are in the clouds of the pick from here on
	local function loose()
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
	local quick = not x.full
	local opening: number = if calm or x.crashOnly then 1 else FallOpenings.Pick(x.landing)
	local ending: number = if calm then 1 else FallEndings.Pick(x.landing, not x.crashOnly)
	F.Opening, F.Ending = opening, ending
	local K: any = { x = x, S = S, B = B, J = J, F = F, me = me, n = n, calm = calm, look = look, SP = SP, petOf = petOf, CLOUD = CLOUD, DARK = DARK, WIDE = WIDE, BLOWN = BLOWN, fire = fire, blaze = blaze, blazeLight = blazeLight,
		V = V, smooth = smooth, out3 = out3, rnd = rnd, span = span, rel = rel, lean = lean, handAt = handAt, pet = pet, hidePets = hidePets, cloud = cloud, grip = grip, beat = beat, more = more, clock = clock, petCry = petCry,
		ask = ask, won = won, loose = loose, strike = strike, sweat = sweat, throw = throw, shatter = shatter, glow = BlockFx.Glow, lamp = lamp, light = function(k: number)
			lampHold = k
		end, now = function(): number
			return T0
		end, fly = fly, ring = ring, turn = function(cf: CFrame) -- the way he and they fly
			heading = cf
		end }

	-- the fall ===================================================================================================================
	-- the way down onto the section's plain, in the plain's own space: r = 1 high under the clouds, 0 = where each one lands
	local WAY = { [0] = V(300, 400, 40), V(352, 462, 72), V(270, 480, -20), V(372, 392, 10) }
	local DOWN = -WAY[0].Unit
	local TOP = 2.4 -- the plain's ground over the crater's floor (WakeSets)
	local DIRT: { Color3 } = { site.Cover[1]:Lerp(WHITE, 0.14), site.Cover[2] }
	local function way(i: number, r: number): Vector3
		return (if i == 0 then site.Player else site.Clouds[i]) + V(0, 2.5, 0) + WAY[i] * r
	end
	-- body i burns at a point of the plain's space, falling along dir: the player with his arms before his face, the clouds turning
	local function meteor(i: number, v: Vector3, dir: Vector3, s: number, k: number?)
		local at = ground(v)
		fire.Body(i, if i == 0 then at - 2 * dir else at, dir, if i == 0 then 1.05 else 1.5, k) -- behind his back, so all of him shows
		if i == 0 then
			me.P, me.R = at, CFrame.lookAt(Vector3.zero, dir, UP) * CFrame.Angles(-rad(70), 0, 0) * CFrame.Angles(0, 0, 0.16 * sin(s * 9))
			blaze.CFrame = SP * CFrame.new(at - 4 * dir)
		else
			cloud(i, at, CFrame.Angles(4 * s + i, 3 * s, 2 * s))
		end
	end
	-- charred rocks that come down with them: where beside his way, how far behind him (of the way), how big
	local BESIDE = { { V(-18, 10, 62), 0.16, 0.9 }, { V(74, -10, -70), -0.08, 1.2 }, { V(-60, 20, -100), 0.1, 1 }, { V(130, 10, -150), 0.2, 1.7 }, { V(-120, -10, -190), 0.02, 1.5 }, { V(50, 30, -260), 0.14, 2.1 }, { V(-210, 30, -330), 0.08, 2.4 } }
	local function shower(r: number)
		for j = 1, fire.Rocks do
			local q = BESIDE[j]
			fire.Rock(j, ground(way(0, r + q[2]) + q[1]), DOWN, q[3])
		end
	end

	local DROP = 0.95 -- how long the strikes' picture is: the riser's top is the crash
	-- the clouds they fell out of drift away over the plain's horizon, and its own sky comes out
	local OPENS: number = if quick then 1.95 else 3 -- seconds from the first picture of the plain
	local leaving = 0
	local function drift(dt: number)
		leaving += dt
		if leaving < 32 then
			S.Deck(520 * math.max(leaving - OPENS + 1.2, 0) ^ 1.3)
		end
	end
	-- the plain under the clouds
	local function toPlain() -- the section's plain in its own light
		dropPets()
		throws0()
		B.Cut(true)
		S.Wads0()
		S.Puffs0()
		S.Rain(0)
		S.Streaks(0)
		S.Layout("plain", -1250)
		S.Rift(0)
		fire.Off()
		S.Sky(nil)
		S.Light(nil, 0)
		WakeSets.Visible(true)
		F.Wind, lampHold = 0, 0
		if env.stage then
			env.stage.Ground() -- its lines of rushing air stand still without wind
		end
	end
	local function burning() -- the last leg begins
		toPlain()
		x.pose(FallPoses.brace, 0.05)
		x.wings("ride")
		x.gaze(nil)
		F.Flail = 0.5
		if J then
			for i = 1, n do
				J.Form(i, 1)
				J.Shape(i, 0) -- the black shapes come back when the dust has gone
			end
		end
	end
	local DAY = { Tint = WHITE, Contrast = 0.05, Saturation = 0.06, In = 0.05 }
	-- 5. from the ground, on fire out of the sky: the clouds hit first, one after another, nearer and nearer; he comes last (the cut)
	local function strikes(real: number)
		local HIT = { [0] = real + 0.01, 0.34 * real, 0.56 * real, 0.76 * real }
		local SPEED = 0.42
		beat("ground", real, { Mm = { 26, 24 }, Hand = 0.8, Roll = { 4, -2 }, Ease = "In", Cam = { ground(V(-52, 7, 58)), ground(V(-50, 8, 53)) }, Look = { ground(V(48, 58, 6)), ground(V(26, 34, 4)), ground(V(4, 17, 2)) }, Grade = DAY }, burning, function(s, u, dt)
			drift(dt)
			for i = 0, n do
				local d = s - HIT[i]
				if d < 0 then
					meteor(i, way(i, -SPEED * d), -WAY[i].Unit, s)
				else -- down: its fire stands up where it hit
					meteor(i, way(i, 0), V(0, -1, 0), s, 1.1 - 0.5 * smooth(d / 0.6))
				end
			end
			shower(-SPEED * (s - HIT[0]) + 0.12)
			blazeLight.Brightness = 0.7 + 1.2 * u * u
			S.Heat(math.max(0.5 * fire.Glowing(), 0.55 * u * u))
		end, (function()
			local list: { { any } } = { { 0, "FallWind", { Stop = true, FadeOut = 0.4 } }, { 0, "WhooshBig", { Volume = 0.9, Land = real } } }
			for i = 1, n do
				table.insert(list, { HIT[i], "HitBoom", { Volume = 0.75, Pitch = 1.2 - 0.07 * i } })
				table.insert(list, { HIT[i], { 1.2 + 0.2 * i, 0.3 } })
				table.insert(list, { HIT[i], function()
					x.flash(0.22)
					fire.Hit(ground(V(site.Clouds[i].X, TOP, site.Clouds[i].Z)), 1, DIRT)
				end })
			end
			return list
		end)())
	end

	-- the crash ==================================================================================================================
	-- 6. his own: white, then every layer of it, then slow
	local MIDDLE = V(2, TOP, 3) -- of the crater
	local DUST: Color3 = RGB(236, 226, 205):Lerp(site.Cover[2], 0.15)
	-- what still burns round the crater when the dust has gone; out before the pick
	local EMBERS = { [0] = V(-15, 3.4, -9), V(20, 3.6, -13), V(-17, 3.2, 12), V(6, 3.8, -17) }
	local function embers(k: number)
		if k <= 0.02 then
			return fire.Off(true)
		end
		for i = 0, n do
			fire.Body(i, ground(EMBERS[i]), V(0, -1, 0), 0.7 * k * span(i + 50, 0.7, 1.2), k)
		end
	end
	-- smoke off the three clouds, in blocks, until the pick is made
	local smokes, owedSmoke, puffNo = false, 0, 0
	local HAZE = { cold = { RGB(104, 90, 152), RGB(128, 116, 174), RGB(152, 142, 194) } }
	local function smoulder(dt: number)
		if not smokes then
			return
		end
		owedSmoke += dt * n * (if calm then 2 else 4.5)
		while owedSmoke >= 1 do
			owedSmoke -= 1
			puffNo += 1
			local c = site.Clouds[puffNo % math.max(n, 1) + 1]
			B.Add("Lump", { v = ground(c + V(span(puffNo, -2, 2), 3.6, span(puffNo + 40, -2.4, -0.6))), vel = V(span(puffNo + 80, -0.5, 0.9), span(puffNo + 120, 2.6, 4.4), -0.6), size = { 0.3, span(puffNo + 160, 0.7, 1.35), 0.05 }, grow = 0.55, life = span(puffNo + 200, 1.3, 2), tone = HAZE, spin = 0.12 })
		end
	end
	local function crash()
		WakeSets.Crater(true)
		B.Cut(true)
		fire.Off()
		fire.Crash(ground(MIDDLE), DIRT)
		x.land()
		x.pose(FallPoses.fistDown, 0.01)
		x.wings("ride")
		F.Flail, F.Breath = 0, 1
		x.hitstop(0.07)
		x.flash(0.95)
		S.Shock(0.1)
		x.shed(14)
		if env.stage then -- two rings of light over the plain, dust off the ground
			local c = x.set * V(2, 3, 2)
			env.stage.Shockwave(c, WHITE:Lerp(site.Cover[3], 0.4), 70, 0.8)
			env.stage.Shockwave(c + UP * 2, RGB(255, 186, 96), 40, 0.5)
			env.stage.Dust(c, DUST, 30, 24)
		end
		for i = 1, n do
			if J then
				J.Bounce(i)
				J.Show(i)
			end
		end
	end
	local function impact(real: number)
		beat("impact", real, { Mm = { 24, 22 }, Hand = 0.7, Ease = "Out", Cam = { ground(V(-40, 9, 78)), ground(V(-47, 15, 96)) }, Look = { ground(V(-2, 20, 0)), ground(V(-4, 33, 0)) }, Grade = { Tint = WHITE, Contrast = 0.08, Saturation = 0.1, In = 0.02 } }, function()
			S.Wads0()
			crash()
		end, function(s, u, dt)
			F.Body = nil
			drift(dt)
			for i = 1, n do -- the three burn on where they lie
				local c = site.Clouds[i]
				fire.Body(i, ground(V(c.X, TOP, c.Z - 2)), V(0, -1, 0), 1.5, 1 - 0.55 * smooth(s / 1.6))
			end
			fire.Body(0, ground(EMBERS[0]), V(0, -1, 0), 1.2, 1 - 0.4 * smooth(s / 1.6))
			local k = fire.Glowing()
			S.Heat(k)
			blaze.CFrame = SP * CFrame.new(ground(MIDDLE + V(0, 12, 3)))
			blazeLight.Brightness = 1.8 * k
		end, {
			{ 0, "HitCrater", { Volume = 1.15 } }, { 0, "LandingBoom", { Volume = 0.6 } }, { 0.01, { 3, 1.1 } }, { 0.12, "RockDebris", { Volume = 0.8 } }, { 0.35, "WhooshBig", { Volume = 0.6, Pitch = 0.75 } },
			{ real * 0.4, "Hush", { For = 0.75, To = 0.05 } },
		})
	end

	-- 7. the quiet: down over the crater to him. A fist in the ground, his back going up and down; he looks up
	-- the way they came, sees the clouds and stands up. This shot's last picture is the pick's
	local function after(real: number)
		local mid = (site.Clouds[1] + site.Clouds[2] + site.Clouds[3]) / 3 + V(0, 2, 0)
		local last = 12 / math.tan(rad(site.Fov) / 2)
		local RISE = real - 0.75
		local KNEEL = RISE - 0.3
		beat("after", real, { Mm = { if calm then last else 24, last }, Hand = 0, Ease = "InOut", -- calm: the pick's own view from the start, for his wings hid the clouds in it (2026-12-23)
			Cam = if calm then { ground(site.Pick) } else { ground(V(-24, 26, 52)), ground(V(-6, 9, 28)), ground(site.Pick) },
			Look = if calm then { ground(site.PickAim) } else { ground(V(-12, 14, -120)), ground(V(-4, 5, -20)), ground(site.PickAim) }, Grade = { Tint = WHITE, In = 0.3 } }, function()
			smokes = true
			WakeSets.Crater(true)
			S.Wads0()
			fire.Cut()
			blaze.CFrame = SP * CFrame.new(ground(MIDDLE + V(0, 6, 0)))
			x.gaze(function(): Vector3?
				return x.set * V(-30, 60, -90) -- up the way they came
			end)
		end, function(s, u, dt)
			F.Body = nil
			drift(dt)
			embers(1 - smooth((u - 0.45) / 0.4))
			smoulder(dt)
			local k = fire.Glowing()
			S.Heat(k)
			blazeLight.Brightness = math.max(1.8 * k, 0.6 * (1 - smooth((u - 0.45) / 0.4)))
			F.Breath = 1 - 0.7 * smooth((u - 0.5) / 0.3)
			if J then
				for i = 1, n do
					J.Shape(i, smooth((s - 0.45) / 0.4))
				end
			end
		end, {
			{ 0.25, "CueAftermath" }, { KNEEL, function()
				x.gaze(function(): Vector3?
					return x.set * mid
				end)
				x.pose("kneel", 0.3, smooth)
			end }, { RISE, function()
				x.pose(FallPoses.resolve, 0.5, smooth)
				x.wings("idle")
				x.face(mid, 0.5)
			end }, { RISE, "ClothRush", { Volume = 0.25 } }, { RISE + 0.2, "CloudCrackle", { Volume = 0.35 } },
		})
	end

	-- the cut --------------------------------------------------------------------------------------------------------------------
	local slow: { any }? = nil
	if x.crashOnly then -- an everyday landing: he comes down with the clouds that hold his pets
		loose()
	else
		FallOpenings.Add(K, opening, quick)
	end
	local endsFrom = #beats
	local endsAt = T0
	if ending ~= 1 then
		slow = FallEndings.Add(K, { ground = ground, site = site, fire = fire, blaze = blaze, blazeLight = blazeLight, drift = drift, burning = burning,
			TOP = TOP, MIDDLE = MIDDLE, DAY = DAY, DIRT = DIRT, DUST = DUST, embers = embers, smoulder = smoulder, crash = crash, smoke = function(on: boolean)
				smokes = on
			end, opensAt = function(seconds: number)
				OPENS = seconds
			end }, ending, quick)
	elseif quick then
		strikes(0.8)
		slow = { { At = T0 + 0.14, Speed = 0.24, For = 0.25, In = 0.05, Out = 0.2 } }
		impact(0.8)
		after(1.3)
	else
		more({ { beats[#beats].len - 0.9, "RiserShort", { Volume = 0.6, Land = 0.9 + DROP } } })
		strikes(DROP)
		slow = { { At = T0 + 0.14, Speed = 0.24, For = 0.5, In = 0.05, Out = 0.25 } }
		impact(1.15)
		after(1.9)
	end
	film = Film.new({ Space = SP, Length = T0, Calm = calm, Shots = shots, Slow = slow, Cues = cues, Sfx = sfx, Shake = x.shake })
	F.Film, F.Length = film, T0
	F.Real = film:Seconds() -- on the clock

	-- the frame ------------------------------------------------------------------------------------------------------------------
	local at, lastT = 0, 0
	if RunService:IsStudio() and Players.LocalPlayer:GetAttribute("QAFallFrom") == "End" then -- a test of an ending: from the last moment before it
		loose()
		film:Jump(math.max(endsAt - 0.8, 0))
		lastT = film.T
	end
	function F.Step(dt: number): number
		film:Step(dt)
		local i = film:Shot()
		if i ~= at then
			at = i
			throws0()
			beats[i].enter()
			film.Hold = if beats[i].press then 1 else nil -- "Fast Cutscenes" never makes a press faster
		end
		local b = beats[i]
		local s = film.T - b.at
		local d = film.T - lastT
		lastT = film.T
		keepClouds() -- a cloud that this shot moves says so itself
		b.step(s, clamp(s / b.len, 0, 1), d)
		if F.Body then
			F.Body = SP * CFrame.new(me.P) * me.R
		end
		lampK = if lampK < 0.02 then 0 else lampK * exp(-dt * 5)
		lampLight.Brightness = math.max(2 * lampK, 1.4 * lampHold) -- a white pet and white hair have to keep their faces in it (2026-12-23: 5 burnt them out)
		local cam = workspace.CurrentCamera
		S.Step(dt, if cam then cam.CFrame else nil)
		fire.Step(d)
		keepBodies()
		B.Step(d, if cam then SP:PointToObjectSpace(cam.CFrame.Position) else nil)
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
		leaving = math.max(leaving, OPENS + 2.4) -- drift goes on from here: the clouds are on their way already
		S.Deck(9999)
		sfx("GlideWind", { Stop = true, FadeOut = 0.35 }) -- loops whose own ends the jump passed over
		sfx("FallWind", { Stop = true, FadeOut = 0.35 })
		blazeLight.Brightness = 0
		S.Heat(0)
		WakeSets.Crater(true)
		F.Body, F.Flail, F.Breath = nil, 0, 0.3
		x.land()
		x.pose(FallPoses.resolve, 0.01)
		x.wings("idle")
		if J then
			for i = 1, n do
				J.Form(i, 1)
				J.Shape(i, 1)
				J.Settle(i)
				J.Show(i)
			end
		end
		smokes = true
	end
	function F.Leave()
		film:Stop()
		if asked and asked.Stop then
			asked:Stop()
		end
		S.Wads0()
		S.Bolts0()
		S.Heat(0)
		blazeLight.Brightness = 0
	end
	function F.Idle(dt: number) -- under the pick: the clouds drift off, the last smoke goes up, he gets his breath back
		F.Breath = math.max(F.Breath - 0.1 * dt, 0)
		S.Haze(dt)
		drift(dt)
		smoulder(dt)
		fire.Step(dt)
		keepClouds()
		keepBodies()
		local cam = workspace.CurrentCamera
		B.Step(dt, if cam then SP:PointToObjectSpace(cam.CFrame.Position) else nil)
	end
	function F.Calm() -- the pick is made: no more smoke off the clouds, and the light is the reveal's from here
		smokes = false
		S.Haze(9)
	end
	local gone = false
	function F.Destroy()
		if gone then
			return
		end
		gone = true
		F.Leave()
		dropPets()
		S.Destroy()
		fire.Destroy()
		B.Destroy()
		rig:Destroy()
	end
	-- Studio: the running film's shot list for tools/film_sheet.py (name, start, length: real seconds without the crash's slow motion)
	local list, at0 = {}, 0
	for i, b in beats do
		local real = b.len * (shots[i].Pace or 1)
		table.insert(list, string.format("%s:%.3f:%.3f", b.name, at0, real))
		at0 += real
	end
	Players.LocalPlayer:SetAttribute("QAFilmShots", table.concat(list, " "))
	Players.LocalPlayer:SetAttribute("QAFallEndsFrom", endsFrom) -- how many of them are the opening's
	return F
end

return M
