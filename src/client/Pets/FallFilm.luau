--!strict
-- FallFilm (2026-12-21, docs/FILM_PLAN.md film 1 "Stolen"; remade 2026-12-22, owner: "The fight / cloud cutscene still isnt up to par
-- with my standerds", "Add some variation for the reveal / fight scene as the player progresses", "Use the salute animation less, have
-- more human expression / visuals"): what a player sees from the end of the wings' power to the pick. Five parts, each with its own light:
--   the calm     three sky pets round him in the evening; a shape comes up behind his back and opens its eyes
--   the giant    all of him against a rift of light; his roar; his hand takes the pets
--   the fight    one of three (Pets/FallFights), by how far the player is; one press in it changes what he does, never the time it takes
--   the fall     on his back, away from what he reached for; on fire down to the section's plain
--   the crash    in blocks and in layers (Pets/Meteors); then the quiet, he gets up, and three clouds lie round him
-- About 18 s; the short cut (landings from the 2nd on, in a section already seen) 7 to 8 s: the giant, the press, the blow, the crash
-- (owner, 2026-12-24: "Make the falling cutscene / battle shorter"; it was 38 and 13 s). Colours and what the storm throws: Pets/FallLooks.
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
	env: any, set: CFrame, calm: boolean, full: boolean, crashOnly: boolean?, J: any?, -- crashOnly: no giant and no fight, the last leg alone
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
	local opening: number = if calm or x.crashOnly then 1 else FallOpenings.Pick(x.landing)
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
	-- 1. a crane up over the player and the three pets, to the whole canyon in the evening
	local function crane(real: number)
		beat("crane", real, { Mm = { 20, 22 }, Hand = 0.15,
			Cam = if calm then rel(2, 21, 58) else { rel(17, -11, 38), rel(6, 13, 52), rel(1, 24, 60) },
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
			{ 0.7, "PetGreet", { Volume = 0.3, Pitch = 1.3 } }, { 0.9, "WhooshBy", { Volume = 0.35, Pitch = 0.9 } }, { 1.15, "PetGreet", { Volume = 0.3, Pitch = 1.5 } },
		})
	end

	-- 2. from ahead, back over all four: the storm's shadow runs in over the sea, and what comes up behind them opens its eyes. The pets
	-- see it, he feels it: the lens goes in to his face as the lightning lights it
	local function shadow(real: number)
		beat("shadow", real, { Mm = { 30, 28, 32 }, Hand = 0.3, Ease = "In", Cam = { rel(7, 4.5, 25), rel(5, 2.2, 19), rel(2.8, 0.6, 11) }, Look = { rel(0, 7, -30), rel(0, 10.5, -40), rel(-0.4, 5, -14) },
			Grade = { Tint = WHITE:Lerp(PALE, 0.12), Contrast = 0.06, Saturation = -0.04, In = 1 } }, function()
			heading = CFrame.Angles(0, PI, 0) -- the lens looks back the way they came, so they fly the other way here
			S.Layout("arena", -60)
			S.Puffs0(STORM)
			S.Light("clear", 0)
			x.gaze(nil)
			x.pose(FallPoses.soar, 0.2)
			A.Set({ eyes = 0, mouth = 0, fists = 0.45, swing = 0, dark = 1, clench = 0, look = Vector2.zero })
		end, function(s, u, dt)
			me.P = V(0, 60 + 0.5 * sin(s * 2), 40 * s)
			me.R = heading * lean(60 - 30 * smooth((s - 0.85) / 0.3), rad(4) * sin(s * 2))
			fly(WIDE, s, HUDDLE, smooth((s - 0.48) / 0.37), PI * smooth((s - 0.33) / 0.22)) -- they turn round and come close
			local z = -1500 + 1900 * out3(s / 0.9)
			S.Dark(z)
			S.Shade(if s < 1.1 then z else nil, 1 - smooth((s - 0.75) / 0.33))
			monster(V(0, -330 + 290 * out3((s - 0.05) / 1.25), -330), PI, 21)
			A.Set({ eyes = if s < 0.9 then 0 else out3((s - 0.9) / 0.16) })
			S.Swell(0.6 * smooth(u))
			S.Rift(0.75 * smooth((s - 0.33) / 0.45)) -- a dull light behind him: his shape, before his eyes open
			lamp.CFrame = SP * CFrame.new(me.P + V(3, 3.5, 7))
			lampHold = if calm then 0.4 * smooth((s - 0.9) / 0.25) else 0 -- no lightning under Reduced Motion: a steady light on the face
		end, {
			{ 0, "CueDread" }, { 0.02, "RiserReverse", { Volume = 0.5 } }, { 0.35, "GlideWind", { Stop = true, FadeOut = 0.8 } }, { 0.05, "WhooshBig", { Volume = 0.6, Land = 0.8 } }, { 0.05, function()
				S.Light("dusk", 0.7)
				S.Sky(look.night)
			end }, { 0.36, petCry(1, 0.3, 1) }, { 0.55, "BedStorm", { FadeIn = 0.6 } }, { 0.88, function()
				x.pose(FallPoses.flinch, 0.14, out3)
				sweat(5)
			end }, { 0.9, "HitSub", { Volume = 0.9 } }, { 0.9, { 0.6, 0.6 } }, { 1.1, function()
				thunder(V(-150, 430, -470), V(-120, 0, -430), 7, 1, 0.8)
			end }, { 1.18, "BreathIn", { Volume = 0.5 } }, { 1.42, function()
				strike(0.55)
				S.Bolt(V(126, 380, -420), V(104, 0, -400), 5)
				sweat(4)
			end },
		})
	end

	-- the giant ==================================================================================================================
	local STEEL = { Tint = WHITE:Lerp(look.rift, 0.1), Contrast = 0.08, Saturation = 0.04, In = 0.1 }
	-- 3. all of him, from under the player's feet: he comes up out of the sea in front of a rift of light, a flash shows him, he roars; then
	-- his hand comes down and takes the pets, it throws the player aside toward the lens (in the whole fight against the breath the pets
	-- stay: there it is his breath that takes them)
	local function giant(real: number)
		local ROAR = if quick then 0.74 else 0.95
		local LIT = 0.5 * ROAR
		local SNATCH = if quick or fight ~= 2 then real - 0.78 else 99
		local MOUTH = V(0, 66, -196)
		local function voice(radius: number): () -> () -- a wave of it, out of his mouth at the lens
			return function()
				ring(MOUTH + V(0, 0, 14), radius, 0.9, CFrame.Angles(rad(90), 0, 0), look.bolt)
			end
		end
		beat("giant", real, { Mm = { 23, 20 }, Hand = 0.3, Ease = "InOut",
			Cam = if calm then { V(21, 50, 47) } else { V(9, 55, 23), V(15, 51, 33), V(20, 51, 42) }, -- a still lens stands out of his way when he is thrown
			Look = { V(0, 74, -200), V(0, 112, -240), V(0, 112, -240) }, Grade = STEEL }, function()
			heading = CFrame.identity
			S.Layout("arena", 0)
			S.Dark(9999)
			S.Rain(1)
			S.Puffs0(STORM)
			S.Light("giant", 0)
			lampHold = 0
			F.Flail = 0.1
			x.pose("sputter", 0.1)
			x.wings("hover")
			A.Set({ eyes = 1, mouth = 0, fists = 0.1, swing = 0, dark = 0.62, clench = 0, look = Vector2.new(0, -0.5) }) -- a dark shape until the flash shows him
			x.gaze(function(): Vector3?
				return SP * V(0, 60 + 80 * smooth((film.T - beats[film:Shot()].at) / real), -200)
			end)
		end, function(s, u, dt)
			local r = s - ROAR
			local up = out3(s / ROAR)
			spray(10, 16, V(0, 0, -238), s * 0.8, 11)
			S.Rift(if r > 0 then 1 else 0.25 + 0.75 * smooth(s / (0.4 * real)))
			if r > 0 then
				for i = 1, 14 do -- a ring of cloud from round his mouth past the lens, never over it
					local a = 2 * PI * (i + 0.4 * rnd(i)) / 14
					local d = math.max(r - 0.03 * rnd(i + 30), 0)
					local out = 64 + 185 * out3(d / 1.1) * span(i + 60, 0.75, 1.1)
					S.Wad(if i > 9 then i + 16 else i, CFrame.new(MOUTH.X + cos(a) * out, MOUTH.Y + sin(a) * out * 0.62, MOUTH.Z + 330 * d * span(i + 90, 0.85, 1.15)) * CFrame.Angles(i + 5 * d, 2 * d, i), 6 + 52 * clamp(d / 0.8, 0, 1), if i % 3 == 0 then STORM else PALE)
				end
				S.Push(out3(r / 0.7)) -- the walls and the player thrown back
				me.P = V(0, 60 + 1.5 * sin(r * 9) * exp(-r * 2), 6 + 9 * out3(r / 0.5) + 3 * r)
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
		end, {
			{ 0.02, function()
				strike(1)
				S.Bolt(V(-330, 470, -560), V(-250, -10, -520), 8)
			end }, { 0.02, "HitThunder1", { Volume = 0.9, For = 2, FadeOut = 1.5 } }, { 0.05, "RockDebris", { Volume = 0.6 } }, { 0.05, { 0.9, 0.7 * real } }, { 0.05, "RainLoop", { Volume = 0.4 } }, { 0.1, "WhooshBig", { Volume = 0.8, Pitch = 0.7 } }, { 0.2, "RiserShort", { Volume = 0.6, Land = ROAR - 0.2 } },
			{ LIT, function() -- the flash that shows him: two bolts, left and right of him
				A.Set({ dark = 0, mouth = 0.35, clench = 0.6 })
				strike(1)
				S.Bolt(V(-180, 520, -640), V(-288, -10, -430), 9)
				S.Bolt(V(230, 520, -640), V(287, -10, -430), 9)
			end }, { LIT, "HitBraam", { Volume = 0.8, For = 2, FadeOut = 1.5 } }, { LIT + 0.02, "HitThunder2", { Volume = 1, For = 2, FadeOut = 1.5 } }, { ROAR - 0.34, "Hush", { For = 0.6, To = 0.06 } }, { ROAR - 0.34, "MonsterBreath", { Volume = 0.8, Over = true } },
			{ ROAR, function()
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
			end }, { ROAR + 0.2, voice(210) }, { ROAR + 0.42, voice(250) }, { ROAR, "MonsterRoar", { Volume = 1.5, For = 3, FadeOut = 1.5 } }, { ROAR, "HitBoom", { Volume = 0.8, For = 2, FadeOut = 1.2 } }, { ROAR + 0.04, { 2.4, 1.2 } },
			{ ROAR + 0.1, petCry(1, 0.4, 0.9) }, { ROAR + 0.35, "WhooshBig", { Volume = 0.8 } }, { ROAR + 0.3, "FeatherFlutter", { Volume = 0.6 } }, { ROAR + 0.36, function()
				x.pose("gustHit", 0.2, out3)
				x.shed(9)
			end }, { ROAR + 0.85, function()
				x.shed(5)
				S.Streaks(0)
			end },
		})
		if quick then
			more({ { 0, "BedStorm", { FadeIn = 0.2 } }, { 0, "CueDread" } })
		end
		if SNATCH < 99 then
			more({ { SNATCH - 0.1, "WhooshBig", { Volume = 0.9, Pitch = 0.8, Land = 0.3 } }, { SNATCH + 0.2, "HitBoom", { Volume = 1.4 } }, { SNATCH + 0.2, "HitSub", { Volume = 1.2 } }, { SNATCH + 0.2, "Whack", { Volume = 1.5 } }, { SNATCH + 0.2, petCry(1, 0.6, 1.1) }, { SNATCH + 0.2, { 1.6, 0.4 } }, { SNATCH + 0.2, function()
				x.pose("flail", 0.08, out3)
				x.wings("ride")
				gust(V(0, 62, 14), V(0, 0, 10), 40, 10, 4, 0.6)
			end } })
		else
			more({ { real - 0.4, "Hush", { For = 0.6, To = 0.06 } }, { real - 0.35, "MonsterBreath", { Volume = 1.25, Over = true } } })
		end
	end

	-- the fall ===================================================================================================================
	-- the way down onto the section's plain, in the plain's own space: r = 1 high in the storm, 0 = where each one lands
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

	-- 4. on his back, away from the lens and what he reaches for; the clouds that hold his pets fall round him, the fire begins
	local DROP = 0.95 -- how long the next picture is: the riser's top is the crash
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
			{ 0, "FallWind", { Volume = 0.6, Pitch = 1.1 } }, { 0, "ClothRush", { Volume = 0.6 } }, { 0.05, "WhooshLow", { Volume = 0.6 } }, { 0.2, "RiserShort", { Volume = 0.6, Land = real - 0.2 + DROP } }, { 0.4, "WhooshFast", { Volume = 0.45 } }, { 0.5 * real, "FireWings", { Volume = 0.7 } }, { 0.75, "WhooshFast", { Volume = 0.45, Pitch = 1.1 } },
		})
	end

	-- the storm leaving over the plain's horizon: he looks back at what he has done, then turns away
	local LEAVE = V(-44, -50, -470) -- just past the plain's edge: farther out the haze takes his colour
	local LOOKS_BACK: number = if quick then 1.95 else 3 -- seconds from the first picture of the plain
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
	-- 5. from the ground, on fire out of the storm: the clouds hit first, one after another, nearer and nearer; he comes last (the cut)
	local function strikes(real: number)
		local HIT = { [0] = real + 0.01, 0.34 * real, 0.56 * real, 0.76 * real }
		local SPEED = 0.42
		beat("ground", real, { Mm = { 26, 24 }, Hand = 0.8, Roll = { 4, -2 }, Ease = "In", Cam = { ground(V(-52, 7, 58)), ground(V(-50, 8, 53)) }, Look = { ground(V(48, 58, 6)), ground(V(26, 34, 4)), ground(V(4, 17, 2)) }, Grade = DAY }, burning, function(s, u, dt)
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

	-- 7. the quiet: down over the crater to him. A fist in the ground, his back going up and down; he looks after the storm, reaches
	-- (the short cut leaves that out), lets the arm sink, sees the clouds and stands up. This shot's last picture is the pick's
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
			{ 0.25, "CueAftermath" }, { 0.4, "HitThunder2", { Volume = 0.22, Pitch = 0.8 } }, { 0.4, function()
				S.Bolt(ground(V(-150, 300, -600)), ground(V(-120, 0, -600)), 5)
			end }, { KNEEL, function()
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
		if not quick then
			more({ { 0.35, function()
				x.pose(FallPoses.skyReach, 0.3, smooth)
			end } })
		end
	end

	-- the cut --------------------------------------------------------------------------------------------------------------------
	local slow: { any }? = nil
	if x.crashOnly then -- an everyday landing: no giant, he comes down with the clouds that hold his pets
		loose()
	elseif opening ~= 1 then
		FallOpenings.Add(K, opening, quick)
	elseif quick then
		giant(1.9)
	else
		crane(1.8)
		shadow(1.7)
		giant(2.4)
	end
	local fightFrom = #beats
	if not x.crashOnly then
		FallFights.Add(K, fight, quick)
	end
	local endsAt = T0
	if ending ~= 1 then
		slow = FallEndings.Add(K, { ground = ground, site = site, fire = fire, blaze = blaze, blazeLight = blazeLight, goAway = goAway, burning = burning,
			TOP = TOP, MIDDLE = MIDDLE, DAY = DAY, DIRT = DIRT, DUST = DUST, embers = embers, smoulder = smoulder, crash = crash, smoke = function(on: boolean)
				smokes = on
			end, looksBack = function(seconds: number)
				LOOKS_BACK = seconds
			end }, ending, quick)
	elseif quick then
		strikes(0.8)
		slow = { { At = T0 + 0.14, Speed = 0.24, For = 0.25, In = 0.05, Out = 0.2 } }
		impact(0.8)
		after(1.3)
	else
		fall(1.1)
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
	if RunService:IsStudio() and Players.LocalPlayer:GetAttribute("QAFallFrom") == "End" then -- a test of an ending: from the fight's last moment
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
