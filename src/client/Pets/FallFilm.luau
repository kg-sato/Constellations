--!strict
-- FallFilm (2026-12-21, docs/FILM_PLAN.md film 1 "Stolen"; remade 2026-12-22, owner: "The fight / cloud cutscene still isnt up to par
-- with my standerds", "Add some variation for the reveal / fight scene as the player progresses", "Use the salute animation less, have
-- more human expression / visuals"): what a player sees from the end of the wings' power to the pick. Five parts, each with its own light:
--   the calm     three sky pets round him in the evening, a hand on a head; a shape comes up behind his back
--   the giant    an eye, before which he is a dot; all of him against a rift of light; his roar; his hand takes the pets, the last one out
--                of the player's fingers
--   the fight    one of three (Pets/FallFights), by how far the player is; one press in it changes what he does, never the time it takes
--   the fall     on his back, away from what he reached for; out of the storm's belly on fire, down with him to the section's plain
--   the crash    in blocks and in layers (Pets/Meteors); then the quiet, he gets up, and three clouds lie round him
-- 38 s; the short cut (landings from the 4th on, in a section already seen) 13 s. Colours and what the storm throws: Pets/FallLooks.
-- Since 2026-12-23 (owner: "Some of our animations / cutscenes are repetitive / isnt different enough") the calm with the giant before the
-- fight and the fall with the crash after it take turns too: Pets/FallOpenings and Pets/FallEndings lay the others' beats; the first of
-- each is the one below, and the one of the first landing of all and of Reduced Motion. F.Opening, F.Ending = which ones it is.
-- Each beat owns one shot (Cine/Film): its camera, its sounds and shakes, and a Step that places everybody from the scene's own clock, so
-- slow motion slows them all. WakeReveal owns the character, the poses, the screen and the pick.
--   New(x) -> F           x = WakeReveal's hands (see the type), builds the set
--   F.Length              scene seconds;  F.Real = on the clock;  F.Fight = which fight it is
--   F.Step(dt) -> number  once a frame; returns the scene time that passed. F.Body = the character's CFrame in the world, nil once
--                         it is on the ground (WakeReveal's own ground pose takes over); F.Wind = how fast the air rushes up past it;
--                         F.Flail = how hard the limbs flutter, 0..1;  F.Breath = how hard he breathes on the ground, 0..1
--   F.View() -> CFrame, fov;  F.Done();  F.Light = the light its first shot is in, for the clouds that open it
--   F.Settle()            a skip: the crater, the clouds and the player as the last shot leaves them
--   F.Leave()             the pick begins: the lens and the colours go back; the monster walks on over the horizon in F.Idle(dt)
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
local FallFights = here("FallFights")
local CutsceneArt = here("CutsceneArt")
local WakeSets = here("WakeSets")
local BlockFx = here("BlockFx")
local Meteors = here("Meteors")

local M = {}

export type Hands = {
	env: any, set: CFrame, calm: boolean, full: boolean, J: any?, slots: { any }, site: any, rarityOf: (number) -> (string, any),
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
	S.Sky(if x.full then look.sky else look.night) -- its pictures take a third of a second to come: under the clouds that open the film
	local F: any = { Body = SP * CFrame.new(0, 60, 0), Wind = 0, Flail = 0, Breath = 0, Light = (if x.full then CALM else PALE):Lerp(WHITE, 0.3) }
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
	local A = CutsceneArt.StormMonster()
	A.model.Parent = nil
	A.Set({ glow = BlockFx.Glow((look.rift :: Color3):Lerp(look.pale, 0.35)) }) -- the light in his mouth is his storm's
	local hands: { any } = { CutsceneArt.StormHand(), CutsceneArt.StormHand() } -- the one that holds the pets, the other
	local function show(m: Model?, on: boolean)
		if m and (m.Parent ~= nil) ~= on then
			m.Parent = if on then workspace else nil
		end
	end
	for _, h in hands do
		show(h.model, false)
	end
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
	for i = 2, #x.slots do -- the first one is the one he holds on to: one that has front paws, when there is one
		local a, b = petOf[1], petOf[i]
		if a and b and not a.m:FindFirstChild("LegFR", true) and b.m:FindFirstChild("LegFR", true) then
			petOf[1], petOf[i] = b, a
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
		end
	end
	local n = #x.slots
	-- the pets round the player: loose, close and frightened, blown away by the roar
	local WIDE = { V(-9, 2.5, -8), V(10.5, -2, -3), V(-3, 6.5, 9) }
	local HUDDLE = { V(-5.8, 1.5, 2), V(4.6, -4.2, 1.5), V(-0.5, 6, 4) }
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
	-- the storm's grip on a pet: three dark lumps of cloud turning round it
	local function grip(i: number, v: Vector3, T: number, k: number, size: number)
		for j = 1, 3 do
			local a = T * 7 + j * 2 * PI / 3 + i
			local r = size * (1.5 - 0.95 * k)
			S.Wad(3 * (i - 1) + j, CFrame.new(v + V(cos(a) * r, 0.5 * r * sin(a * 1.3) - 0.25 * size, sin(a) * r)) * CFrame.Angles(a, a * 0.7, 0), math.max(size * k, 0.05), if j == 2 then DEEP else STORM)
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

	-- what the storm of this section throws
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
	-- one of them breaks: its own colour in crumbs, a puff of the storm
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
	-- a burst of cloud out of a point: `dir` its way and speed, `wide` how far it spreads
	local function gust(v: Vector3, dir: Vector3, wide: number, count: number, size: number, life: number)
		for j = 1, math.ceil(count * (if calm then 0.5 else 1)) do
			local d = V(span(3 * j + count, -1, 1), span(5 * j + count, -1, 1), span(7 * j + count, -1, 1)) * wide
			B.Add(if j % 3 == 0 then "Boom" else "Lump", { v = v + 0.1 * d, vel = dir * span(j, 0.5, 1) + d, drag = 1.6, size = { 0.2 * size, 0.5 * size * span(j + 2, 0.7, 1.2), 0.05 }, grow = 0.4,
				life = life * span(j + 5, 0.7, 1), tone = if j % 2 == 0 then CLOUD else DARK, spin = 0.3, wait = 0.1 * rnd(j + 11) })
		end
	end

	-- lightning with all that belongs to it: the light, the bolt from a down to b, its thunder, a jolt, the cloud it throws up there
	local claps = 0
	local function thunder(a: Vector3, b: Vector3, width: number, k: number, volume: number)
		claps += 1
		strike(k)
		S.Bolt(a, b, width)
		sfx(if claps % 2 == 1 then "HitThunder1" else "HitThunder2", { Volume = volume, Pitch = 1 + 0.05 * (claps % 3), For = 2, FadeOut = 1.5 })
		x.shake(0.7, 0.35)
		for j = 1, if calm then 2 else 5 do
			local d = V(span(j + claps, -1, 1), 0, span(3 * j + claps, -1, 1))
			B.Add("Boom", { v = b + 5 * d, vel = 24 * d + V(0, span(5 * j + claps, 55, 95), 0), fall = 105, size = { 2, span(7 * j + claps, 5.5, 9), 0.2 }, grow = 0.4, life = span(j + 9, 0.9, 1.2), tone = if j % 2 == 0 then CLOUD else DARK, spin = 0.3 })
		end
	end
	-- a ring of light that flies outward, `tilt` = how it stands
	local function ring(v: Vector3, radius: number, seconds: number, tilt: CFrame, color: Color3)
		if env.stage then
			env.stage.Shockwave(SP * v, color, radius, seconds, tilt)
		end
	end

	-- the villain's places ---------------------------------------------------------------------------------------------------------
	local BIG = 18 -- 350 studs tall
	local function monster(v: Vector3, yaw: number, k: number, pitch: number?)
		show(A.model, true)
		A.Place(SP * CFrame.new(v) * CFrame.Angles(0, yaw, 0) * CFrame.Angles(-(pitch or 0), 0, 0), k)
	end
	local function hand(which: number, cf: CFrame, k: number, curl: number, thumb: number, spread: number?, torn: number?)
		local h = hands[which]
		if h then
			show(h.model, true)
			h.Set({ curl = curl, thumb = thumb, spread = spread or 0, torn = torn or 0 })
			h.Place(SP * cf, k)
		end
	end
	-- the same by where its hollow is, the palm turned to `to` (a stage direction), the fingers up
	local function palm(which: number, v: Vector3, to: Vector3, k: number, curl: number, thumb: number, spread: number?, torn: number?, tip: CFrame?)
		local cf = CFrame.lookAt(v, v + to) * (tip or CFrame.identity)
		hand(which, cf * CFrame.new(V(0, -5.2, 2.6) * k), k, curl, thumb, spread, torn)
	end
	-- a hand that comes down over the pets: the fingers to the player, the palm down
	local CLAW = CFrame.fromMatrix(Vector3.zero, V(-1, 0, 0), V(0, -0.25, 0.97).Unit)
	local function noHand(which: number)
		local h = hands[which]
		if h then
			show(h.model, false)
		end
	end
	local function away() -- all of him out of the picture
		show(A.model, false)
		for _, h in hands do
			show(h.model, false)
		end
	end
	-- cloud thrown up where something as big as a hill comes out of the sea, s seconds old
	local function spray(from: number, count: number, v: Vector3, s: number, k: number)
		for j = 0, count - 1 do
			local i = from + j
			local d = clamp(s - 0.05 * rnd(i), 0, 3)
			local a = j * 2.4
			local r = 1.8 * k + span(i, 3.8, 8.6) * k * d
			S.Wad(i, CFrame.new(v + V(cos(a) * r, (span(i + 20, 8.8, 18) * d - 10.5 * d * d) * k - 1.5 * k, sin(a) * r)) * CFrame.Angles(2 * d + i, i, d), (1.4 + 2.4 * clamp(d * 1.6, 0, 1)) * k, if i % 2 == 0 then PALE else STORM)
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
	local function answered(): boolean -- pressed already, not only going to be
		return asked ~= nil and asked.Grade ~= nil
	end

	-- the pets are in the storm's own clouds from here on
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
	-- the blow that ends the fight
	local function struck(pose: any?)
		x.hitstop(0.09)
		x.flash(0.75)
		S.Shock(0.07)
		strike(1)
		B.Star(me.P, 24, 0.24)
		ring(me.P, 22, 0.5, CFrame.Angles(rad(70), 0, rad(20)), look.bolt)
		sfx("Whack", { Volume = 0.9 })
		sfx("FeatherFlutter", { Volume = 0.8 })
		sfx("CloudCrackle", { Volume = 0.6 })
		x.pose(pose or FallPoses.arch, 0.02) -- there in the frame that is held
		x.wings(nil)
		F.Flail = 1
		x.shed(16)
	end

	local quick = not x.full
	local fight = FallFights.Pick(x.zone, x.wing, x.landing)
	F.Fight = fight
	local opening: number = if calm then 1 else FallOpenings.Pick(x.landing)
	local ending: number = if calm then 1 else FallEndings.Pick(x.landing)
	F.Opening, F.Ending = opening, ending
	if opening ~= 1 then
		F.Light = FallOpenings.Light(opening, look, x.full)
	end
	local K: any = { x = x, S = S, B = B, A = A, J = J, F = F, me = me, n = n, calm = calm, look = look, SP = SP, BIG = BIG, HUDDLE = HUDDLE, petOf = petOf, CLOUD = CLOUD, DARK = DARK,
		V = V, smooth = smooth, out3 = out3, rnd = rnd, span = span, rel = rel, lean = lean, handAt = handAt, show = show, hands = hands, pet = pet, hidePets = hidePets, cloud = cloud, grip = grip, monster = monster, hand = hand, palm = palm,
		away = away, noHand = noHand, spray = spray, beat = beat, more = more, clock = clock, petCry = petCry, ask = ask, won = won, answered = answered, loose = loose, struck = struck, strike = strike, thunder = thunder, sweat = sweat, gust = gust, throw = throw, throws0 = throws0,
		shatter = shatter, glow = BlockFx.Glow, lamp = lamp, light = function(k: number)
			lampHold = k
		end, now = function(): number
			return T0
		end, fly = fly, CLAW = CLAW, WIDE = WIDE, BLOWN = BLOWN, sfx = sfx, ring = ring, fight = fight, turn = function(cf: CFrame) -- the way he and they fly
			heading = cf
		end, clockNow = function(): number -- the film's scene second, for a gaze
			return film.T
		end }

	-- the calm ===================================================================================================================
	local WARM = { Tint = WHITE:Lerp(CALM, 0.3), Contrast = 0.06, Saturation = 0.06, In = 0.05 }
	local SOFT = CALM:Lerp(WHITE, 0.22)
	-- 1. a crane up out of the sea, over the player and the three pets, to the whole canyon in the evening
	local function crane(real: number)
		beat("crane", real, { Mm = { 20, 22 }, Hand = 0.15,
			Cam = if calm then rel(2, 21, 58) else { rel(23, -29, 30), rel(16, -9, 40), rel(6, 13, 52), rel(1, 24, 60) },
			Look = if calm then rel(0, -6, -100) else function(): Vector3
				return SP * (me.P + V(0, 0, -8):Lerp(V(0, -9, -120), smooth((film.T / real - 0.4) / 0.6)))
			end, Grade = WARM }, function()
			S.Layout("canyon")
			S.Light("calm", 0)
			S.Dark(-9999)
			S.Rift(0)
			x.pose(FallPoses.soar, 0.05)
			x.wings("fly")
			F.Flail = 0.08
			-- thin clouds by the camera's way up and across the player's way
			for i, q in { { 20, 12, 8, 30 }, { 40, 20, -8, 34 }, { 25, 38, -22, 16 }, { -8, 50, -14, 18 }, { 16, 72, -46, 14 }, { -44, 46, -150, 44 }, { 38, 40, -190, 40 }, { -24, 66, -240, 34 } } do
				S.Puff(i, CFrame.new(q[1], q[2], q[3]) * CFrame.Angles(0, i, 0), q[4], SOFT)
			end
		end, function(s, u, dt)
			me.P = V(0, 60 + 1.4 * sin(s * 1.5), -34 * s)
			me.R = lean(66, rad(7) * sin(s * 1.3))
			fly(WIDE, s)
		end, {
			{ 0, "BedSky", { FadeIn = 0.4 } }, { 0, "CueCalm" }, { 0.02, "WhooshLow", { Volume = 0.6 } }, { 0.3, "GlideWind", { Volume = 0.3 } },
			{ 1.5, "WhooshBy", { Volume = 0.35, Pitch = 0.9 } }, { 2, "PetGreet", { Volume = 0.2, Pitch = 1.3 } }, { 2.5, "PetGreet", { Volume = 0.2, Pitch = 1.5 } },
		})
	end

	-- 2. close, from ahead of him: his hand on a pet's head, another rolls over for them, the evening behind
	local function side(real: number)
		beat("side", real, { Mm = { 40, 44 }, Hand = 0.2, Soft = 0.3, Cam = { rel(-1, -2.6, -17), rel(-5.5, -1.6, -15.5) }, Look = { rel(-1.6, 0.4, -0.5), rel(-2, 0.4, -0.5) } }, function()
			S.Layout("gap") -- past a break in the wall: the evening sky, far towers, the sea under them
			S.Puffs0()
			for i, q in { { 60, 40, 70, 40 }, { 96, 78, 60, 52 }, { 120, 30, 150, 70 }, { 424, 176, 266, 230 }, { 820, 290, 150, 330 }, { 300, 236, 380, 130 }, { 640, 90, 250, 260 } } do -- banks out over the sea in three depths
				S.Puff(i, CFrame.new(q[1], q[2], q[3]) * CFrame.Angles(0, 0.9 + 0.4 * i, 0), q[4], SOFT)
			end
			x.pose(FallPoses.petting, 0.05)
		end, function(s, u, dt)
			me.P = V(0, 60 + 0.7 * sin(s * 2), -40 * s)
			me.R = lean(50, rad(6) * sin(s * 1.5) + rad(5))
			fly({ WIDE[1], V(6.5, 3.4, 3), V(1.5, -4.6, 7) }, s)
			-- the first one flies with its head in his hand and pushes up into it
			local p = petOf[1]
			if p then
				local h = handAt("Left")
				pet(1, h + V(-0.4, -0.34 * p.tall - 0.25 + 0.22 * sin(5.5 * s), 0.9), CFrame.Angles(rad(8), -0.35 + 0.12 * sin(4 * s), rad(9) * sin(5.5 * s)))
			end
			local roll = smooth((s - 0.6) / 0.75)
			if petOf[2] and roll > 0 and roll < 1 and not calm then -- the roll, with a little rise at its top
				pet(2, me.P + V(6.5, 3.4 + 2 * sin(PI * roll), 3), CFrame.Angles(0, 0, -2 * PI * roll))
			end
			local i = if s < 1.45 then 1 else 2
			x.gaze(function(): Vector3?
				return if petOf[i] then SP * petOf[i].at.Position else nil
			end)
		end, {
			{ 0.05, "PetGreet", { Volume = 0.4, Pitch = 1.35 } }, { 0.7, "WhooshBy", { Volume = 0.45, Pitch = 1.3 } }, { 1.2, "PetJoy", { Volume = 0.45 } },
		})
	end

	-- 3. from ahead, back over all four: the storm's shadow runs in over the sea, and what comes up behind them opens its eyes. The pets
	-- see it, he feels it: the lens goes in to his face as the lightning lights it
	local function shadow(real: number)
		beat("shadow", real, { Mm = { 30, 28, 32 }, Hand = 0.3, Ease = "In", Cam = { rel(7, 4.5, 25), rel(5, 2.2, 19), rel(2.8, 0.6, 11) }, Look = { rel(0, 7, -30), rel(0, 10.5, -40), rel(-0.4, 5, -14) },
			Grade = { Tint = WHITE:Lerp(PALE, 0.12), Contrast = 0.06, Saturation = -0.04, In = 1.4 } }, function()
			heading = CFrame.Angles(0, PI, 0) -- the lens looks back the way they came, so they fly the other way here
			S.Layout("arena", -60)
			S.Puffs0(STORM)
			S.Light("clear", 0)
			x.gaze(nil)
			x.pose(FallPoses.soar, 0.2)
			A.Set({ eyes = 0, mouth = 0, fists = 0.45, swing = 0, dark = 1, clench = 0, look = Vector2.zero })
		end, function(s, u, dt)
			me.P = V(0, 60 + 0.5 * sin(s * 2), 40 * s)
			me.R = heading * lean(60 - 30 * smooth((s - 1.15) / 0.4), rad(4) * sin(s * 2))
			fly(WIDE, s, HUDDLE, smooth((s - 0.65) / 0.5), PI * smooth((s - 0.45) / 0.3)) -- they turn round and come close
			local z = -1500 + 1900 * out3(s / 1.2)
			S.Dark(z)
			S.Shade(if s < 1.5 then z else nil, 1 - smooth((s - 1) / 0.45))
			monster(V(0, -330 + 290 * out3((s - 0.1) / 1.7), -330), PI, 21)
			A.Set({ eyes = if s < 1.2 then 0 else out3((s - 1.2) / 0.16) })
			S.Swell(0.6 * smooth(u))
			S.Rift(0.75 * smooth((s - 0.45) / 0.6)) -- a dull light behind him: his shape, before his eyes open
			lamp.CFrame = SP * CFrame.new(me.P + V(3, 3.5, 7))
			lampHold = if calm then 0.4 * smooth((s - 1.2) / 0.3) else 0 -- no lightning under Reduced Motion: a steady light on the face
		end, {
			{ 0, "CueDread" }, { 0.02, "RiserReverse", { Volume = 0.5 } }, { 0.5, "GlideWind", { Stop = true, FadeOut = 0.8 } }, { 0.1, "WhooshBig", { Volume = 0.6, Land = 1.1 } }, { 0.1, function()
				S.Light("dusk", 0.9)
			end }, { 0.05, function()
				S.Sky(look.night)
			end }, { 0.5, petCry(1, 0.3, 1) }, { 0.8, "BedStorm", { FadeIn = 0.6 } }, { 1.2, "HitSub", { Volume = 0.9 } }, { 1.2, { 0.6, 0.6 } }, { 1.18, function()
				x.pose(FallPoses.flinch, 0.14, out3)
				sweat(5)
			end }, { 1.5, function()
				thunder(V(-150, 430, -470), V(-120, 0, -430), 7, 1, 0.8)
			end }, { 1.62, "BreathIn", { Volume = 0.5 } }, { 1.95, function()
				strike(0.55)
				S.Bolt(V(126, 380, -420), V(104, 0, -400), 5)
				sweat(4)
			end },
		})
	end

	-- the giant ==================================================================================================================
	local STEEL = { Tint = WHITE:Lerp(look.rift, 0.1), Contrast = 0.08, Saturation = 0.04, In = 0.1 }
	-- 4. he has turned round: an eye as big as a hill opens, and he is a dot before it
	local function eye(real: number)
		local k = 58
		beat("eye", real, { Mm = { 24, 25 }, Hand = 0.3, Cam = { V(-15, 64, 62), V(-9, 61, 47) }, Look = { V(3, 70, -80), V(4, 69, -80) }, Grade = STEEL }, function()
			heading = CFrame.identity
			S.Layout("arena", -500)
			S.Dark(9999)
			S.Light("dusk", 0)
			S.Rain(0.8)
			S.Puffs0(PALE)
			x.wings("hover")
			x.pose("sputter", 0.05)
			F.Flail = 0.1
			x.gaze(function(): Vector3?
				return SP * V(6, 74, -175)
			end)
			for i, q in { { -58, 24, -128, 60 }, { 74, 18, -116, 74 }, { -96, 118, -150, 70 } } do -- cloud before him, for how far away he is
				S.Puff(i, CFrame.new(q[1], q[2], q[3]) * CFrame.Angles(0, i, 0), q[4], if i == 3 then STORM else PALE)
			end
			lamp.CFrame = SP * CFrame.new(2, 63, -9)
		end, function(s, u, dt)
			me.P = V(0, 60 + 0.4 * sin(s * 2.4), 5 * out3((s - 0.75) / 0.5) + 1.5 * s)
			me.R = lean(4 - 16 * out3((s - 0.75) / 0.3))
			monster(V(160 - 2 * s, -396 + 4 * s, -378 + 5 * s), PI, k)
			local lid = 0.22 * out3((s - 0.15) / 0.12) + 0.78 * out3((s - 0.7) / 0.14) - 0.22 * smooth((s - 1.65) / 0.2)
			local to = smooth((s - 1.12) / 0.22)
			A.Set({ eyes = clamp(lid, 0, 1), mouth = 0, dark = 0.5, look = Vector2.new(0.95, 0.3):Lerp(Vector2.new(-0.1, -0.35), to) })
			fly(HUDDLE, s)
			lampHold = 0.5 * clamp(lid, 0, 1)
		end, {
			{ 0.05, "RainLoop", { Volume = 0.4, FadeIn = 0.3 } }, { 0.15, "MonsterBreath", { Volume = 0.7 } }, { 0.7, "HitBraam", { Volume = 0.8, For = 2, FadeOut = 1.5 } }, { 0.7, { 0.5, 0.5 } }, { 0.7, function()
				thunder(V(-190, 420, -420), V(-160, 0, -380), 7, 0.6, 0.6)
			end }, { 0.76, function()
				x.pose(FallPoses.horror, 0.16, out3)
				x.wings("flare")
				sweat(7)
			end }, { 0.82, "BreathIn", { Volume = 0.6 } }, { 0.9, petCry(1, 0.3, 0.9) }, { 1.14, "WhooshLow", { Volume = 0.5, Pitch = 0.7 } }, { 1.6, "MonsterGrowl", { Volume = 0.7, Pitch = 0.8 } },
			{ 1.25, "Heartbeat", { Volume = 0.8 } }, { 1.7, "Heartbeat", { Volume = 0.9 } },
		})
	end

	-- his face in front of the player at stage z 0
	local MOUTH = V(0, 66, -196)
	-- the roar: a ring of cloud from round his mouth past the lens, `s` seconds old; the walls and the player thrown back
	local function roarRing(s: number, count: number)
		for i = 1, count do
			local a = 2 * PI * (i + 0.4 * rnd(i)) / count
			local d = clamp(s - 0.03 * rnd(i + 30), 0, 9)
			local out = 64 + 185 * out3(d / 1.1) * span(i + 60, 0.75, 1.1) -- from round his mouth, never over it
			S.Wad(if count < 22 and i > 9 then i + 16 else i, CFrame.new(MOUTH.X + cos(a) * out, MOUTH.Y + sin(a) * out * 0.62, MOUTH.Z + 330 * d * span(i + 90, 0.85, 1.15)) * CFrame.Angles(i + 5 * d, 2 * d, i), 6 + 52 * clamp(d / 0.8, 0, 1), if i % 3 == 0 then STORM else PALE)
		end
		S.Push(out3(s / 0.7))
		me.P = V(0, 60 + 1.5 * sin(s * 9) * exp(-s * 2), 6 + 9 * out3(s / 0.5) + 3 * s)
	end
	local function voice(radius: number): () -> () -- a wave of it, out of his mouth at the lens
		return function()
			ring(MOUTH + V(0, 0, 14), radius, 0.9, CFrame.Angles(rad(90), 0, 0), look.bolt)
		end
	end
	local function roarCues(at: number): { { any } }
		return { { at, function()
			S.Light("storm", 0.12)
			S.Rift(1)
			A.Set({ mouth = 1, fists = 1, clench = 1, dark = 0, eyes = 0.85, look = Vector2.new(0, -0.4) })
			strike(0.8)
			voice(170)()
			x.pose("shield", 0.1, out3)
			x.wings("ride")
			S.Streaks(1.6)
			F.Flail = 0.9
			for i = 1, 3 do -- three waves of cloud out of his throat, the big lumps round the edge
				for j = 1, 9 do
					local a = 2 * PI * (j + 0.5 * i) / 9
					B.Add("Boom", { v = MOUTH + V(20 * cos(a), 12 * sin(a), 6), vel = V(62 * cos(a), 40 * sin(a), 300), drag = 0.5, size = { 3, 15, 4 }, grow = 0.8, life = 1.1, tone = if (i + j) % 3 == 0 then DARK else CLOUD, wait = 0.24 * (i - 1), spin = 0.4 })
				end
			end
		end }, { at + 0.2, voice(210) }, { at + 0.42, voice(250) }, { at, "MonsterRoar", { Volume = if quick then 1.5 else 1.35, For = 3, FadeOut = 1.5 } }, { at, "HitBoom", { Volume = 0.8, For = 2, FadeOut = 1.2 } }, { at + 0.04, { 2.4, 1.2 } },
			{ at + 0.35, "WhooshBig", { Volume = 0.8 } }, { at + 0.3, "FeatherFlutter", { Volume = 0.6 } }, { at + 0.4, function()
				x.pose("gustHit", 0.2, out3)
				x.shed(9)
			end }, { at + 0.85, function()
				x.shed(5)
				S.Streaks(0)
			end } }
	end
	-- the flashes that show him: two bolts, left and right of him
	local function lit(k: number, a: number, b: number)
		strike(k)
		S.Bolt(V(a, 520, -640), V(1.6 * a, -10, -430), 9)
		S.Bolt(V(b, 520, -640), V(1.25 * b, -10, -430), 9)
	end
	-- 5. all of him, from under the player's feet: he comes up out of the sea in front of a rift of light, three flashes
	-- the short cut: he roars in the same shot, then his hand comes down and takes the pets, it throws the player aside toward the lens
	-- (against the breath it is his breath that takes them)
	local function giant(real: number)
		local ROAR = if quick then 0.98 else 99
		local SNATCH = if quick and fight ~= 2 then real - 0.78 else 99
		beat("giant", real, { Mm = { 23, 20 }, Hand = 0.3, Ease = "InOut",
			Cam = if calm and quick then { V(21, 50, 47) } else { V(9, 55, 23), V(15, 51, 33), V(20, 51, 42) }, -- a still lens stands out of his way when he is thrown
			Look = if quick then { V(0, 74, -200), V(0, 112, -240), V(0, 112, -240) } else { V(0, 74, -200), V(0, 128, -240), V(0, 150, -250) }, Grade = STEEL }, function()
			S.Layout("arena", 0)
			S.Dark(9999)
			S.Rain(1)
			S.Puffs0(STORM)
			S.Light("giant", 0)
			lampHold = 0
			F.Flail = 0.1
			x.pose("sputter", 0.1)
			x.wings("hover")
			A.Set({ eyes = 1, mouth = 0, fists = 0.1, swing = 0, dark = 0.62, clench = 0, look = Vector2.new(0, -0.5) }) -- a dark shape until the last flash shows him
			x.gaze(function(): Vector3?
				return SP * V(0, 60 + 80 * smooth((film.T - beats[film:Shot()].at) / real), -200)
			end)
		end, function(s, u, dt)
			local r = s - ROAR
			local up = out3(s / (if quick then ROAR else 0.9 * real))
			spray(10, 16, V(0, 0, -238), s * 0.8, 11)
			S.Rift(if r > 0 then 1 else 0.25 + 0.75 * smooth(s / (0.4 * real)))
			if r > 0 then
				roarRing(r, 14)
				me.R = lean(-14 * smooth(r / 0.3), rad(9) * sin(r * 7) * exp(-r * 1.5))
				monster(V(0, -30, -300 + 34 * out3(r / 0.35)), PI, 20, rad(9) * out3(r / 0.3))
			else
				me.P = V(0, 60 + 0.4 * sin(s * 2), 6)
				me.R = lean(-10)
				monster(V(0, -210 + 180 * up, -300), PI, 20)
				A.Set({ fists = 0.1 + 0.75 * smooth((s - 0.4 * real) / (0.4 * real)), clench = u })
			end
			local d = s - SNATCH
			if d < 0 then
				return fly(HUDDLE, s, BLOWN, out3(r / 0.9))
			end
			local k, shut, off = 5, smooth((d - 0.2) / 0.12), math.max(d - 0.36, 0)
			local v = V(-1, 62, 14) + V(-20, 70, -190) * (1 - out3(d / 0.26)) + V(-60, 90, -900) * off * off
			hand(1, CFrame.new(v) * CLAW * CFrame.new(V(0, -5.2, 2.6) * k), k, 0.08 + 0.62 * shut, shut, 0.7 - 0.5 * shut)
			for i = 1, n do
				pet(i, (me.P + BLOWN[i] * (1 - 0.5 * smooth(d / 0.2))):Lerp(v + V(({ -4, 4, 0 })[i], ({ -2, -3, 2 })[i], ({ 6, 5, 2 })[i]), shut), CFrame.Angles(0.4 * sin(16 * d + i), PI * shut, 0.4 * sin(19 * d + 2 * i)))
			end
			me.P += V(15, -9, 13) * out3((d - 0.04) / 0.4)
			me.R = lean(-10 - 50 * out3((d - 0.04) / 0.3), rad(-80) * smooth((d - 0.04) / 0.7))
		end, if quick then roarCues(ROAR) else {})
		more({ { 0.02, function()
			strike(1)
			S.Bolt(V(-330, 470, -560), V(-250, -10, -520), 8)
		end }, { 0.02, "HitThunder1", { Volume = 0.9, For = 2, FadeOut = 1.5 } }, { 0.05, "RockDebris", { Volume = 0.6 } }, { 0.05, { 0.9, 0.7 * real } }, { 0.1, "WhooshBig", { Volume = 0.8, Pitch = 0.7 } } })
		if quick then
			more({ { 0, "BedStorm", { FadeIn = 0.2 } }, { 0, "CueDread" }, { 0.05, "RainLoop", { Volume = 0.4 } }, { 0.5, function()
				A.Set({ dark = 0, mouth = 0.35, clench = 0.6 })
				lit(1, -180, 230)
			end }, { 0.5, "HitBraam", { Volume = 0.8, For = 2, FadeOut = 1.5 } }, { 0.52, "HitThunder2", { Volume = 1, For = 2, FadeOut = 1.5 } }, { 0.2, "RiserShort", { Volume = 0.6, Land = ROAR - 0.2 } },
				{ 0.62, "Hush", { For = 0.6, To = 0.06 } }, { 0.62, "MonsterBreath", { Volume = 0.8, Over = true } }, { ROAR + 0.1, petCry(1, 0.4, 0.9) } })
		else -- the breath he draws for the roar, everything else holds its own
			more({ { 0.42 * real, function()
				strike(0.8)
				S.Bolt(V(300, 480, -620), V(350, -10, -560), 8)
			end }, { 0.42 * real, "HitThunder2", { Volume = 0.8, For = 2, FadeOut = 1.5 } }, { 0.3 * real, petCry(1, 0.3, 0.9) }, { 0.35 * real, "RiserShort", { Volume = 0.6, Land = 0.36 * real } }, { 0.71 * real, function()
				A.Set({ dark = 0, mouth = 0.35 })
				lit(1, -180, 230)
			end }, { 0.71 * real, "HitBraam", { Volume = 1, Pitch = 0.92, For = 2, FadeOut = 1.5 } }, { 0.72 * real, "HitThunder1", { Volume = 0.9, Pitch = 0.9, For = 2, FadeOut = 1.5 } }, { 0.72 * real, "MonsterGrowl", { Volume = 0.8 } }, { 0.72 * real, { 0.9, 0.6 } },
				{ real - 0.4, "Hush", { For = 0.7, To = 0.06 } }, { real - 0.35, "MonsterBreath", { Volume = 0.9, Over = true } } })
		end
		if SNATCH < 99 then
			more({ { SNATCH - 0.1, "WhooshBig", { Volume = 0.9, Pitch = 0.8, Land = 0.3 } }, { SNATCH + 0.2, "HitBoom", { Volume = 0.9 } }, { SNATCH + 0.2, "Whack", { Volume = 0.6 } }, { SNATCH + 0.2, petCry(1, 0.6, 1.1) }, { SNATCH + 0.2, { 1.6, 0.4 } }, { SNATCH + 0.2, function()
				x.pose("flail", 0.08, out3)
				x.wings("ride")
				gust(V(0, 62, 14), V(0, 0, 10), 40, 10, 4, 0.6)
			end } })
		elseif quick then
			more({ { real - 0.4, "Hush", { For = 0.6, To = 0.06 } }, { real - 0.35, "MonsterBreath", { Volume = 0.9, Over = true } } })
		end
	end

	-- 6. the roar, from before his mouth: it blows the sea, the walls and the pets away
	local function roar(real: number)
		beat("roar", real, { Mm = { 26, 22 }, Hand = 0.8, Cam = { V(8, 57, 25), V(11, 59, 38) }, Look = { V(0, 84, -200), V(0, 92, -200) } }, function()
			S.Wads0()
		end, function(s, u, dt)
			roarRing(s, 22)
			me.R = lean(-14 * smooth(s / 0.3) + 6 * u, rad(9) * sin(s * 7) * exp(-s * 1.5))
			monster(V(0, -30, -300 + 34 * out3(s / 0.35)), PI, BIG + 1, rad(9) * out3(s / 0.3))
			for i = 1, n do -- the pets tumble back past the player
				pet(i, me.P + HUDDLE[i]:Lerp(BLOWN[i], out3(s / 0.9)), CFrame.Angles(2.2 * s * PI * (if i == 2 then -1 else 1), 0, 1.4 * s))
			end
		end, roarCues(0))
	end

	-- 7. his hand comes in from the edge of the picture and shuts round the three of them. One looks out between its fingers: the player
	-- throws himself after it, has it by a paw and is dragged along
	local OUT = V(2.5, -7.5, 11) -- where the first one hangs out of the fist
	local function steal(real: number)
		local SHUT, HELD, k = 0.46, 0.78, 5
		local C = V(0, 62, -13)
		local function hollow(s: number): Vector3
			if s < SHUT then
				return C + V(0, 26, -120) * (1 - out3(s / 0.36))
			end
			local d = math.max(s - HELD, 0)
			return C + V(0, 3 * smooth(d / 0.5), 3 * smooth((s - SHUT) / 0.12) * (1 - smooth(d / 0.2)) - 58 * d * smooth(d / 0.25))
		end
		local function along(v: Vector3): () -> Vector3 -- the lens runs beside him
			return function(): Vector3
				return SP * (v + V(0, 0, math.min(me.P.Z + 9, 0)))
			end
		end
		beat("steal", real, { Mm = { 28, 30 }, Hand = 0.6, Blend = 0.2, Cam = { along(V(-30, 57, 14)), along(V(-25, 56, 10)) }, Look = { along(V(0, 62, -9)), along(V(0, 60, -13)) }, Grade = { Tint = WHITE, Contrast = 0.07, Saturation = 0.06, In = 0.05 } }, function()
			S.Wads0()
			S.Push(0)
			S.Light("storm", 0)
			A.Set({ mouth = 0, clench = 0, fists = 0 })
			monster(V(-90, -60, -330), PI, BIG)
			x.pose(FallPoses.horror, 0.1, out3)
			x.wings("hover")
			F.Flail = 0.15
			x.gaze(function(): Vector3?
				return if petOf[1] then SP * petOf[1].at.Position else nil
			end)
		end, function(s, u, dt)
			local v = hollow(s)
			local shut = smooth((s - 0.3) / (SHUT - 0.3))
			hand(1, CFrame.new(v) * CLAW * CFrame.new(V(0, -5.2, 2.6) * k), k, 0.08 + 0.6 * shut, shut, 0.7 - 0.5 * shut)
			for i = 1, n do
				local a = V(({ -1.5, 5, -6 })[i], ({ -2.5, -2.5, 3 })[i], ({ 5, 0, 0 })[i])
				pet(i, (if s < SHUT then C else v) + (if i == 1 then a:Lerp(OUT, shut) else a * (1 - 0.35 * shut)), CFrame.Angles((if i == 1 then 0.5 * shut else 0) + 0.3 * sin(s * 14 + i), PI * shut, 0.3 * sin(s * 17 + 2 * i)))
				if i > 1 and s > SHUT then
					grip(i, v + a * 0.65, s, 0.35 + 0.3 * smooth((s - SHUT) / 0.6), 5.5)
				end
			end
			-- his right hand at its paw: he hangs behind it
			local go = out3((s - SHUT) / (HELD - SHUT))
			me.P = V(0, 60.5, 5):Lerp(v + OUT + V(0.6, -1.4, 5.6), go)
			me.R = lean(4 + 72 * go, rad(6) * sin(s * 12) * go)
		end, {
			{ 0, "WhipPan", { Volume = 0.7 } }, { 0, "WhooshBig", { Volume = 0.8, Pitch = 0.8, Land = SHUT } }, { 0.1, petCry(0, 0.5, 1) }, { SHUT, "HitBoom", { Volume = 1.4 } }, { SHUT, "HitSub", { Volume = 1.2 } }, { SHUT, "Whack", { Volume = 1.5 } }, { SHUT, { 1.6, 0.4 } }, { SHUT, function()
				gust(C + V(0, 4, 0), Vector3.zero, 46, 12, 5, 0.7)
				x.pose(FallPoses.lunge, 0.18, out3)
				x.wings("flare")
				F.Flail = 0.2
			end }, { SHUT + 0.05, petCry(1, 0.6, 1.1) }, { SHUT + 0.05, "WingSlam", { Volume = 0.7 } }, { HELD, "Whack", { Volume = 0.35, Pitch = 1.4 } }, { HELD, { 0.6, 0.25 } }, { HELD + 0.05, "WhooshBig", { Volume = 0.7, Pitch = 0.9 } }, { HELD + 0.15, function()
				sweat(6)
				x.shed(4)
			end },
		})
	end

	-- 8. slow, close: his fingers at its paw, the fist behind it. They slide, the last one gives way, and it is gone from an open hand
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
	local function slip(real: number)
		local PACE = 3.3
		local len = real / PACE
		local GIVE = 0.62 * len
		local MARK = V(0, 64, -60) -- where his hand is
		local held, paw, frames = V(1, 3, 0), V(0.5, -1, -1.5), 0 -- his hand on his body, its paw on its body: the first frames measure them
		beat("slip", real, { Pace = PACE, Mm = { 42, 47 }, Hand = 0.25, Soft = 0.6, Ease = "InOut", Cam = if calm then { MARK + V(-13, 5.5, 2.4) } else { MARK + V(8, 9.4, 11.5), MARK + V(6.6, 7.8, 9.6) }, Look = { MARK + V(0.4, 1.4, -1.2), MARK + V(0.5, 1.5, -1.8) }, -- down past his shoulder: the pet's face, the fist round it (still: from the side)
			Grade = { Tint = WHITE:Lerp(PALE, 0.12), Contrast = 0.1, Saturation = -0.12, In = 0.05 } }, function()
			S.Light("still", 0)
			S.Wads0()
			x.wings("ride") -- folded: open they would hide his hand
			F.Flail = 0
			frames = 0
			lampHold = 0.35
			lamp.CFrame = SP * CFrame.new(MARK + V(6, 6, 4))
			for i = 2, n do -- deep in the fist now
				pet(i, AWAY.Position)
			end
			x.gaze(function(): Vector3?
				return if petOf[1] then SP * petOf[1].at.Position else nil
			end)
		end, function(s, u, dt)
			local e = math.max(s - GIVE, 0)
			frames += 1
			me.R = lean(74, rad(5))
			if frames < 8 then
				held = me.R:Inverse() * (handAt("Right") - me.P)
			end
			local at = MARK + V(0.05 * sin(60 * s), 0.05 * sin(47 * s) - 2 * e, 7 * e)
			me.P = at - me.R * held
			local r = CFrame.Angles(0, PI - 0.25, 0) * CFrame.Angles(rad(50) - 1.2 * e, 0, 0.06 * sin(50 * s)) -- reared up, its paws to his hand
			local p = petOf[1]
			if p then
				local part = pawOf(p.m)
				if part and frames < 8 then
					paw = p.at:PointToObjectSpace(SP:PointToObjectSpace(part.Position))
				end
				pet(1, MARK + V(0, 0.15, -0.2 - 0.75 * smooth(s / GIVE)) + V(0, 1.5, -11) * e + V(0, 26, -300) * e * e - r * paw, r)
				local v = p.at.Position - V(0.5, OUT.Y + 1, OUT.Z - 1.5)
				hand(1, CFrame.new(v) * CLAW * CFrame.new(V(0, -5.2, 2.6) * 5), 5, 0.68, 1, 0.2)
			end
			monster(V(-90, -60, -330), PI, BIG)
			-- cloud behind them in three depths, sliding by; lightning glows in it without a sound
			for i, q in { { -46, -22, -50, 34, 3, 0.1 }, { -30, 8, -62, 26, 3, 0.28 }, { -84, 14, -62, 56, 4, 0.2 }, { -60, -46, -26, 44, 4, 0.36 }, { -112, -24, -110, 84, 5, 0.16 }, { -10, 34, -90, 50, 3, 0.4 } } do
				local glow = if calm then 0.35 else math.max(0, 1 - math.abs(s - q[6]) / 0.08)
				S.Puff(i, CFrame.new(MARK + V(q[1], q[2], q[3] + q[5] * 2 * u)) * CFrame.Angles(0, 2 * i + 0.25 * u, 0), q[4], STORM:Lerp(PALE, 0.35):Lerp(look.bolt, 0.8 * glow))
			end
		end, {
			{ 0, "TimeStop", { Volume = 0.7 } }, { 0, "Hush", { For = len, To = 0.04 } }, { 0.05, "Heartbeat", { Volume = 1 } }, { 0.25, "Heartbeat", { Volume = 1 } }, { 0.12, function()
				sweat(5)
			end }, { GIVE, petCry(2, 0.6, 1.2) }, { GIVE, function()
				sweat(5)
			end }, { len - 0.02, "TimeResume", { Volume = 0.8 } }, { len - 0.02, "WhooshFast", { Volume = 0.9, Pitch = 0.75 } },
		})
	end

	-- the fall ===================================================================================================================
	-- the way down onto the section's plain, in the plain's own space: r = 1 high in the storm, 0 = where each one lands
	local WAY = { [0] = V(300, 400, 40), V(352, 462, 72), V(270, 480, -20), V(372, 392, 10) }
	local DOWN = -WAY[0].Unit
	local ACROSS = DOWN:Cross(UP).Unit
	local OVER = ACROSS:Cross(DOWN)
	local TOP = 2.4 -- the plain's ground over the crater's floor (WakeSets)
	local DECK = 300 -- how high the storm hangs over the plain (FallStage)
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

	-- 13. on his back, away from the lens and what he reaches for; the clouds that hold his pets fall round him, the fire begins
	local function fall(real: number)
		local speed = if calm then 40 else 150
		local dice, owed = Random.new(9), 0
		beat("fall", real, { Mm = { 30, 26 }, Hand = 0.7, Roll = { -10, 14 }, Cam = { rel(1.5, 10, 2.5), rel(0.5, 13, 1), rel(-1.5, 18, -2) }, Look = rel(0, -1, 0), Grade = { Tint = WHITE, Contrast = 0.07, Saturation = 0.08, In = 0.1 } }, function()
			S.Sky(nil) -- the section's own for the next shot; from here on the camera looks down
			x.gaze(nil)
			away()
			B.Cut(true)
			S.Wads0()
			S.Rain(0)
			S.Streaks(0)
			S.Layout("fall")
			S.Light("storm", 0)
			S.Dark(9999)
			S.Rift(1)
			lampHold = 0
			x.pose(FallPoses.lost, 0.12, out3)
			x.wings(nil)
			F.Flail = 1
			local wide = if calm then 26 else 0
			for i = 1, S.Puffs do -- he falls through them, never the lens
				local a = i * 2.4
				local r = span(i, 26, 46) + wide
				S.Puff(i, CFrame.new(cos(a) * r, -50 - 24 * i, sin(a) * r) * CFrame.Angles(0.2, i, 0.2), span(i + 5, 24, 44), if i % 3 == 0 then PALE else STORM)
			end
			for i = 10, 23 do -- and past small dark ones, close by
				local a, r = i * 1.9, span(i, 9, 19) + wide
				S.Wad(i, CFrame.new(cos(a) * r, -40 - 17 * (i - 9), sin(a) * r) * CFrame.Angles(i, i, 0), span(i, 3, 8), STORM)
			end
			x.gaze(rel(0, 30, -4))
		end, function(s, u, dt)
			me.P = V(0, -34 - speed * s, 0)
			me.R = CFrame.Angles(0, 0.5 * s - 0.3, 0) * CFrame.Angles(rad(74) + 0.22 * sin(5 * s), 0, 0.2 * sin(4 * s))
			F.Wind = speed * 0.7
			S.Dawn(smooth((u - 0.1) / 0.8)) -- toward the light under the storm
			local hot = smooth((u - 0.38) / 0.5) -- the air begins to burn under his back, its flames lick up past him
			blaze.CFrame = SP * CFrame.new(me.P + V(0, -4, 0))
			blazeLight.Brightness = 1.4 * hot
			owed += dt * hot * (if calm then 14 else 40)
			while owed >= 1 do
				owed -= 1
				local a, r = dice:NextNumber(0, 2 * PI), dice:NextNumber(3.4, 5)
				local lump = dice:NextNumber() < 0.6
				B.Add(if lump then "Boom" else "Bit", { v = me.P + V(r * cos(a), -3.5, r * sin(a)), vel = V(5 * cos(a), dice:NextNumber(12, 30) - speed, 5 * sin(a)), size = if lump then { 0.8, dice:NextNumber(0.9, 1.5) * (0.5 + hot), 0.1 } else { 1.2, 0.8, 0.1 },
					life = dice:NextNumber(0.3, 0.55), tone = if lump then Meteors.FIRE else Meteors.SPARK, spin = 0.6 })
			end
			for i = 1, n do
				local a = i * 2.1 + 0.7 * s
				cloud(i, me.P + V(cos(a) * 12, -6 - 5 * i + 1.5 * sin(3 * s + i), sin(a) * 12), CFrame.Angles(2 * s + i, 3 * s, s))
			end
		end, {
			{ 0, "FallWind", { Volume = 0.6, Pitch = 1.1 } }, { 0, "ClothRush", { Volume = 0.6 } }, { 0.05, "WhooshLow", { Volume = 0.6 } }, { 0.45, "WhooshFast", { Volume = 0.45 } }, { 0.85, "WhooshFast", { Volume = 0.45, Pitch = 1.1 } }, { 0.5 * real, "FireWings", { Volume = 0.6 } },
		})
	end

	-- the storm leaving over the plain's horizon: he looks back at what he has done, then turns away
	local LEAVE = V(-44, -50, -470) -- just past the plain's edge: farther out the haze takes his colour
	local LOOKS_BACK: number = if x.full then 7.9 else 5.2 -- seconds from the first picture of the plain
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
		A.Set({ eyes = 1, mouth = 0, fists = 0.35, dark = 0.2, clench = 0, swing = 0, look = Vector2.zero })
		if J then
			for i = 1, n do
				J.Form(i, 1)
				J.Shape(i, 0) -- the black shapes come back when the dust has gone
			end
		end
	end
	local DAY = { Tint = WHITE, Contrast = 0.05, Saturation = 0.06, In = 0.05 }
	-- 14. under the storm's belly: it glows, they burst through it one after the other and come down past the lens, which turns after them
	local function pierce(real: number)
		local t0 = T0
		local IN = { [0] = 0.5, 0.16, 0.66, 0.9 } -- when each one comes through
		local SPEED = 0.4 -- of the way in a second
		local function r(i: number, s: number): number
			return (DECK - 2.5) / WAY[i].Y - SPEED * (s - IN[i])
		end
		local EYE = way(0, 0.43) + ACROSS * 21 - OVER * 7
		local HOLE = way(0, r(0, IN[0]))
		local hot = Meteors.SPARK.hot
		local HEAT = { hot = { hot[4], hot[3], hot[2] }, glow = 1 }
		beat("pierce", real, { Mm = { 22, 26 }, Hand = 0.6, Roll = { -8, 5 }, Cam = { ground(EYE + V(-3, -6, 4)), ground(EYE) }, Look = function(): Vector3
			local d = clock(t0)
			return SP * ground(HOLE:Lerp(way(0, r(0, math.max(d, IN[0]) + 0.02)), smooth((d - IN[0] - 0.1) / 0.35)))
		end, Grade = DAY }, function()
			burning()
			blaze.CFrame = SP * CFrame.new(ground(HOLE + V(0, -14, 0)))
			for j = 1, 12 do -- the storm's belly swells there and glows through its cracks, hotter and hotter: for a moment there was nothing to see (2026-12-23)
				local a, far = 2 * PI * j / 6, if j > 6 then 21 else 9
				B.Add("Boom", { v = ground(HOLE + V(far * cos(a), 6, far * sin(a))), vel = DOWN * (if j > 6 then 26 else 34), size = { 2, span(j, 7, 10), 0.1 }, grow = 0.92, life = IN[0] + 0.1, tone = if j > 6 then DARK else HEAT, spin = 0.05 })
			end
		end, function(s, u, dt)
			goAway(dt)
			if s < IN[0] then -- fire behind the cloud before they come
				blazeLight.Brightness = 1 + 2.2 * smooth(s / IN[0]) + 0.6 * sin(31 * s)
			end
			for i = 0, n do
				local at = blaze.CFrame
				meteor(i, way(i, r(i, s)), -WAY[i].Unit, s)
				if s < IN[0] then
					blaze.CFrame = at
				end
			end
			shower(r(0, s))
			-- the huge one goes by the lens itself
			local b = (s - 0.72) / 0.62
			fire.Big(if b > 0 and b < 1.5 and not calm then ground(EYE - ACROSS * 24 + OVER * 9 + DOWN * (-190 + 250 * b)) else AWAY.Position, 1.1)
		end, (function()
			local list: { { any } } = { { 0, "WhooshBig", { Volume = 0.8 } }, { 0, { 0.7, 0.5 } }, { 0.95, "WhooshBy", { Volume = 0.9, Pitch = 0.6 } }, { IN[0] + 0.62, "WhooshBy", { Volume = 1, Pitch = 1 } }, { IN[0], "FireWings", { Volume = 0.8 } }, { 1.12, { 1.4, 0.4 } } }
			for i = 0, n do
				table.insert(list, { IN[i], "HitBoom", { Volume = if i == 0 then 0.9 else 0.5, Pitch = 1.15 - 0.08 * i } })
				table.insert(list, { IN[i], { if i == 0 then 1.4 else 0.7, 0.35 } })
				table.insert(list, { IN[i], function() -- the hole: light through it, the storm's own blocks torn out of its edge
					local v = ground(way(i, r(i, IN[i])))
					B.Star(v, if i == 0 then 70 else 46, 0.32)
					for j = 1, 11 do
						local a = 2 * PI * j / 11
						B.Add("Boom", { v = v + V(10 * cos(a), 0, 10 * sin(a)), vel = V(46 * cos(a), -26 - 20 * rnd(j), 46 * sin(a)) + DOWN * 30, drag = 1.5, fall = 26, size = { 3, span(j, 5, 8), 0.1 }, life = span(j + 3, 0.8, 1.3), tone = if j % 3 == 0 then CLOUD elseif j % 3 == 1 then DARK elseif i == 0 then Meteors.FIRE else Meteors.VIOLET.fire, spin = 0.3 })
					end
				end })
			end
			return list
		end)())
	end

	-- 15. with him: from ahead at his face behind his arms, the storm going up and away; then round him to his back, the ground coming
	local BEHIND_HIM = { V(17, 27, 13), V(-12, 32, -30), V(38, 16, -16) }
	local AHEAD = { DOWN * 52 + OVER * 10 - ACROSS * 8, DOWN * 34 + OVER * 8 + ACROSS * 22, DOWN * 30 - OVER * 10 + ACROSS * 14 } -- the clouds overtake him and dive on ahead, over the place they will hit
	local function chase(real: number)
		local FROM, TO = 0.7, 0.13
		local t0 = T0
		local function seat(a: number, b: number, c: number): () -> Vector3 -- along his way, over it, across it
			return function(): Vector3
				return SP * (me.P + DOWN * a + OVER * b + ACROSS * c)
			end
		end
		beat("chase", real, { Mm = { 34, 22 }, Hand = 0.85, Roll = { 10, -9 }, Ease = "InOut", Cam = { seat(10.5, -5.5, 3), seat(9, -4, 10), seat(-2, 5, 16), seat(-13, 9.5, 5) }, Look = function(): Vector3
			return SP * (me.P + OVER * 0.6 + DOWN * (if calm then 3 else 15 * smooth((clock(t0) / real - 0.6) / 0.4)))
		end, Grade = DAY }, function()
			if quick then
				burning()
			end
			fire.Cut()
			fire.Big(AWAY.Position, 1)
			S.Wads0()
			F.Flail = 1
			F.Wind = 190
		end, function(s, u, dt)
			goAway(dt)
			local r = FROM + (TO - FROM) * u
			meteor(0, way(0, r), DOWN, s)
			local k = smooth((u - 0.2) / 0.6)
			for i = 1, n do
				local w = V(sin(s * 3 + i * 2), sin(s * 4 + i), cos(s * 3.4 + i)) * (if calm then 0 else 1.6)
				meteor(i, way(0, r) + (BEHIND_HIM[i] or BEHIND_HIM[1]):Lerp(AHEAD[i] or AHEAD[1], k) + w, DOWN, s)
			end
			shower(r)
			blazeLight.Brightness = 1.2
		end, {
			{ 0, "DiveWhoosh", { Volume = 0.8 } }, { 0.05, "ClothRush", { Volume = 0.6 } }, { 0.5 * real, "WhooshFast", { Volume = 0.7, Pitch = 0.75 } }, { 0.8 * real, "WhooshLow", { Volume = 0.6, Pitch = 1.2 } },
			{ 0.3, "RiserShort", { Volume = 0.6, Land = real - 0.3 + (if quick then 1 else 1.3) } }, { 0.1, { 0.5, 1.2 } }, { 0.36 * real, function() -- one look past his arms at what is coming
				x.pose(FallPoses.horror, 0.2)
			end }, { 0.36 * real + 0.4, function()
				x.pose(FallPoses.brace, 0.12, out3)
			end },
		})
	end

	-- 16. from the ground: the clouds hit first, one after another, nearer and nearer; he comes last (the cut)
	local function strikes(real: number)
		local HIT = { [0] = real + 0.01, 0.34 * real, 0.56 * real, 0.76 * real }
		local SPEED = 0.42
		beat("ground", real, { Mm = { 26, 24 }, Hand = 0.8, Roll = { 4, -2 }, Ease = "In", Cam = { ground(V(-52, 7, 58)), ground(V(-50, 8, 53)) }, Look = { ground(V(48, 58, 6)), ground(V(26, 34, 4)), ground(V(4, 17, 2)) } }, function()
			fire.Cut()
			B.Cut(true)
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
	-- 17. his own: white, then every layer of it, then slow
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
			goAway(dt)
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

	-- 18. the quiet: down over the crater to him. A fist in the ground, his back going up and down; he looks after the storm, reaches,
	-- lets the arm sink, sees the clouds and stands up. This shot's last picture is the pick's
	local function after(real: number)
		local mid = (site.Clouds[1] + site.Clouds[2] + site.Clouds[3]) / 3 + V(0, 2, 0)
		local last = 12 / math.tan(rad(site.Fov) / 2)
		beat("after", real, { Mm = { if calm then last else 24, last }, Hand = 0, Ease = if quick then "InOut" else "Move", -- calm: the pick's own view from the start, for his wings hid the clouds in it (2026-12-23)
			Cam = if calm then { ground(site.Pick) } elseif quick then { ground(V(-24, 26, 52)), ground(V(-6, 9, 28)), ground(site.Pick) } else { ground(V(-26, 19, 38)), ground(V(-15, 10.5, 22)), ground(V(-9.5, 5, 18.5)), ground(site.Pick) },
			Look = if calm then { ground(site.PickAim) } elseif quick then { ground(V(-12, 14, -120)), ground(V(-4, 5, -20)), ground(site.PickAim) } else { ground(V(-3, 4, 0)), ground(V(-3, 3, 6)), ground(V(-2, 3.4, 4)), ground(site.PickAim) }, Grade = { Tint = WHITE, In = 0.3 } }, function()
			smokes = true
			WakeSets.Crater(true)
			S.Wads0()
			fire.Cut()
			blaze.CFrame = SP * CFrame.new(ground(MIDDLE + V(0, 6, 0)))
			x.gaze(function(): Vector3?
				return x.set * V(-30, 26, -300)
			end)
		end, function(s, u, dt)
			F.Body = nil
			goAway(dt)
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
			{ if quick then 0.25 else 0.6, "CueAftermath" }, { if quick then 0.4 else 1, "HitThunder2", { Volume = 0.22, Pitch = 0.8 } }, { if quick then 0.4 else 1, function()
				S.Bolt(ground(V(-150, 300, -600)), ground(V(-120, 0, -600)), 5)
			end }, { real * 0.2, function()
				x.pose(FallPoses.skyReach, 0.3, smooth)
			end }, { real * 0.46, function()
				x.gaze(function(): Vector3?
					return x.set * mid
				end)
				x.pose("kneel", 0.3, smooth)
			end }, { real * 0.6, function()
				x.pose(FallPoses.resolve, 0.5, smooth)
				x.wings("idle")
				x.face(mid, 0.5)
			end }, { real * 0.6, "ClothRush", { Volume = 0.25 } }, { real * 0.75, "CloudCrackle", { Volume = 0.35 } },
		})
	end

	-- the cut --------------------------------------------------------------------------------------------------------------------
	local slow: { any }? = nil
	if opening ~= 1 then
		FallOpenings.Add(K, opening, quick)
	elseif x.full then
		crane(2.8)
		side(2.1)
		shadow(2.3)
		eye(2.1)
		giant(2.6)
		roar(1.4)
		steal(1.2)
		slip(1.6)
	else
		giant(2.9)
	end
	local fightFrom = #beats
	FallFights.Add(K, fight, quick) -- 9 s, quick 3.3 s
	local endsAt = T0
	if ending ~= 1 then
		slow = FallEndings.Add(K, { ground = ground, site = site, fire = fire, blaze = blaze, blazeLight = blazeLight, goAway = goAway, toPlain = toPlain, burning = burning, meteor = meteor, shower = shower,
			way = way, WAY = WAY, DOWN = DOWN, TOP = TOP, DECK = DECK, MIDDLE = MIDDLE, DAY = DAY, DIRT = DIRT, DUST = DUST, embers = embers, smoulder = smoulder, crash = crash, smoke = function(on: boolean)
				smokes = on
			end, looksBack = function(seconds: number)
				LOOKS_BACK = seconds
			end }, ending, quick)
	elseif x.full then
		fall(1.4)
		pierce(1.8)
		chase(2.1)
		strikes(1.3)
		slow = { { At = T0 + 0.14, Speed = 0.24, For = 0.9, In = 0.05, Out = 0.25 } }
		impact(2.2)
		after(3)
	else
		chase(1.5)
		strikes(1)
		slow = { { At = T0 + 0.14, Speed = 0.24, For = 0.5, In = 0.05, Out = 0.2 } }
		impact(1.5)
		after(2.1)
	end
	film = Film.new({ Space = SP, Length = T0, Calm = calm, Shots = shots, Slow = slow, Cues = cues, Sfx = sfx, Shake = x.shake })
	F.Film, F.Length = film, T0
	F.Real = film:Seconds() -- on the clock

	-- the frame ------------------------------------------------------------------------------------------------------------------
	local at, lastT = 0, 0
	if RunService:IsStudio() and Players.LocalPlayer:GetAttribute("QAFallFrom") == "End" then -- a test of an ending: from the fight's last moment
		loose()
		film:Jump(endsAt - 0.8)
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
		b.step(s, clamp(s / b.len, 0, 1), d)
		if F.Body then
			F.Body = SP * CFrame.new(me.P) * me.R
		end
		if A.model.Parent and leaving == 0 then
			A.Step(d)
		end
		lampK = if lampK < 0.02 then 0 else lampK * exp(-dt * 5)
		lampLight.Brightness = math.max(2 * lampK, 1.4 * lampHold) -- a white pet and white hair have to keep their faces in it (2026-12-23: 5 burnt them out)
		local cam = workspace.CurrentCamera
		S.Step(dt, if cam then cam.CFrame else nil)
		fire.Step(d)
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
		leaving = math.max(leaving, LOOKS_BACK + 2.4) -- goAway goes on from here: the storm is on its way already
		S.Deck(9999)
		sfx("GlideWind", { Stop = true, FadeOut = 0.35 }) -- loops whose own ends the jump passed over
		sfx("FallWind", { Stop = true, FadeOut = 0.35 })
		blazeLight.Brightness = 0
		S.Heat(0)
		S.Shade(nil, 0)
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
		A.Set({ eyes = 1, mouth = 0, fists = 0.35, dark = 0.2, clench = 0, swing = 0 })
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
		for i, h in hands do
			h.Destroy()
			hands[i] = nil
		end
	end
	function F.Idle(dt: number) -- under the pick: the storm walks off, the last smoke goes up, he gets his breath back
		F.Breath = math.max(F.Breath - 0.1 * dt, 0)
		S.Haze(dt)
		goAway(dt)
		smoulder(dt)
		fire.Step(dt)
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
		A.Destroy()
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
	Players.LocalPlayer:SetAttribute("QAFallFightFrom", fightFrom) -- how many of them are the opening's
	return F
end

return M
