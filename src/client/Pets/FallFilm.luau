--!strict
-- FallFilm: from the last drop of stamina to the pick, one film for every landing (1 January 2027, owner: "remove the middle cutscenes during the minigame where you and the pets
-- are traveling together, instead make on that shows you immediately after running out of stamina and falling with the pets"). About 4 s, the first landing of all about 5.5 s:
--   drop     where he was flying, in the same frame as his stamina ends: he tips over and falls away from the lens, his hands up to it, and catches fire. No cut, no cover. The
--            server's answer (which three pets) comes meanwhile; while it does not, the fall runs in slow motion
--   burn     he and his three pets, all four burning, out of the storm's eye at the lens and past it
--   ground   from the plain: the pets strike one after another, he comes last
--   impact   his own crash in blocks and layers (Pets/Meteors)
--   after    three clouds lie round him, a pet in each; he gets up. Its last picture is the one the pick's lens leaves from (site.Pick, PickAim, Fov)
-- Light, sky and air are the pick's storm from the first picture on (Pets/FallAir, FallStage). Colours: Pets/FallLooks. One shot a beat (Cine/Film), and a step that places everybody
-- from the scene's own clock, so slow motion slows them all. WakeReveal owns the character, the poses, the screen and the pick.
--   New(x) -> F           x = WakeReveal's hands (see the type): the drop runs from the next F.Step
--   F.Cast(c)             the server has answered: the clouds, the pets, the plain; after the drop the rest of the film plays
--   F.Step(dt) -> number  once a frame; returns the scene time that passed. F.Body = the character's CFrame in the world, nil once it is on the ground (WakeReveal's own ground
--                         pose takes over); F.Flail = how hard the limbs flutter, 0..1;  F.Breath = how hard he breathes on the ground, 0..1
--   F.View() -> CFrame, fov;  F.Done()
--   F.Settle()            a skip: the crater, the clouds and the player as the last shot leaves them
--   F.Leave()             the pick begins: the lens is free; the last smoke goes up in F.Idle(dt)
--   F.Calm()              the pick is made: the three clouds stop smoking
--   F.Destroy()
-- Stage space (FallStage): 700 studs over the crash plain (WakeSets); -Z ahead. ground(v) = a plain point in stage space.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local PetsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("PetsConfig") :: ModuleScript) :: any
local Client = (script.Parent :: Instance).Parent :: Instance
local Film = require(Client:WaitForChild("Cine"):WaitForChild("Film") :: ModuleScript) :: any
local function here(name: string): any
	return require((script.Parent :: Instance):WaitForChild(name, 10) :: ModuleScript) :: any
end
local FallLooks, FallPoses, WakeSets, BlockFx = here("FallLooks"), here("FallPoses"), here("WakeSets"), here("BlockFx")

local M = {}

export type Hands = {
	env: any, set: CFrame, zone: number, -- the section he fell in
	from: CFrame, vel: Vector3, -- his body and how he flew when his stamina ended
	pose: (any, number, ((number) -> number)?) -> (), -- a name of Flight/BodyPose or a pose
	wings: (string?) -> (), sfx: (string, any?) -> (), shake: (number, number) -> (),
	hitstop: (number) -> (), flash: (number) -> (), shed: (number) -> (), gaze: ((() -> Vector3?)?) -> (), limb: (string) -> BasePart?,
	land: () -> (), -- the character is on the ground at the site's Player spot from here on, his face to the clouds (WakeReveal's ground mode)
}
export type Cast = { J: any?, slots: { any }, site: any, rarityOf: (number) -> (string, any), full: boolean } -- full = the first landing: a little more time

local UP, WHITE = Vector3.yAxis, Color3.new(1, 1, 1)
local RGB = Color3.fromRGB
local rad, sin, cos, exp, clamp, PI = math.rad, math.sin, math.cos, math.exp, math.clamp, math.pi
local AWAY = CFrame.new(0, 4000, 4000) -- as BlockFx
local PETS = 3
local DROP, WAITS = 0.45, 0.05 -- seconds of the drop; how fast its clock runs while the server has not answered
local LIT = 0.24 -- the second of it he catches fire at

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
	local env, sfx, Stage = x.env, x.sfx, newest("FallStage")
	local HIGH = Stage.HIGH
	local SP = x.set * CFrame.new(0, HIGH, 0)
	local look = FallLooks.Of(x.zone)
	local STORM, PALE = look.storm :: Color3, look.pale :: Color3
	local S = Stage.New(SP, look)
	local A = newest("FallAir").New(SP, look, S)
	local B = BlockFx.New(SP, false)
	local fire = newest("Meteors").New(SP, PETS, false, B)
	local F: any = { Body = x.from, Wind = 0, Flail = 0.5, Breath = 0 }
	local film: any = nil
	local function ground(v: Vector3): Vector3
		return Vector3.new(v.X, v.Y - HIGH, v.Z)
	end

	-- the character in stage space: me.P where he is, me.R how he lies
	local me = { P = Vector3.zero, R = CFrame.identity }
	local rig = Instance.new("Folder")
	rig.Name = "FallFilm"
	rig.Parent = workspace
	-- light that is not the sky's: a lamp on the actors, the fire's on the ground. There from the start: a light switched on this far from the hub takes seconds to come
	local function lampAt(color: Color3): (Part, PointLight)
		local p = Instance.new("Part")
		p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
		p.Size, p.Transparency, p.CFrame = Vector3.one, 1, SP
		p.Parent = rig
		local l = Instance.new("PointLight")
		l.Color, l.Range, l.Brightness, l.Shadows = color, 60, 0.02, false
		l.Parent = p
		return p, l
	end
	local lamp, lampLight = lampAt(WHITE:Lerp(look.bolt, 0.4))
	local blaze, blazeLight = lampAt(RGB(255, 168, 88))

	local petOf: { [number]: { m: Model, at: CFrame, mid: number, tall: number } } = {}
	local pvc = env.pvc
	local function pet(i: number, v: Vector3, r: CFrame) -- v = its middle
		local p = petOf[i]
		if p then
			p.at = CFrame.new(v) * r
			pvc.MoveRevealPet(p.m, SP * p.at * CFrame.new(0, -p.mid, 0), true)
		end
	end
	local function dropPet(i: number)
		local p = petOf[i]
		if p then
			pvc.RemoveRevealPet(p.m)
			petOf[i] = nil
		end
	end
	-- no smoke through or before him and the pets
	local function keepBodies()
		local root = x.limb("HumanoidRootPart")
		B.Keep(0, if F.Body then SP:PointToObjectSpace(F.Body.Position) elseif root then SP:PointToObjectSpace(root.Position) else nil, 4.5)
		for i = 1, PETS do
			local p = petOf[i]
			B.Keep(i, if p and p.at.Y < 3000 then p.at.Position else nil, if p then math.max(0.6 * p.tall, 3) else 0)
		end
	end
	local function petCry(k: number, volume: number): () -> ()
		return function()
			sfx("PetYelp", { Volume = volume, Pitch = 1 + 0.12 * k })
		end
	end

	-- the drop: where he was flying --------------------------------------------------------------------------------------------
	local cam0 = workspace.CurrentCamera
	local eye, fov = CFrame.new(x.from.Position) * CFrame.new(0, 7, 16), 70
	if cam0 and (cam0.CFrame.Position - eye.Position).Magnitude < 60 then -- (a test starts it far from the lens)
		eye, fov = cam0.CFrame, cam0.FieldOfView
	end
	local flat = x.vel * V(1, 0, 1)
	local ahead = if flat.Magnitude > 1 then flat.Unit else -Vector3.zAxis
	local BACK = CFrame.lookAt(Vector3.zero, ahead) * CFrame.Angles(-rad(80), 0, 0) -- he lies along his way, his head ahead
	local t, lit, coughed = 0, false, 0
	local function glide(): Vector3 -- the speed he still has
		return flat * (1 - exp(-5 * t)) / 5
	end
	local function fallen(): number
		return 10 * t + 64 * t * t
	end
	local SMOKE = { cold = { RGB(128, 112, 156), RGB(168, 154, 190) } }
	local function dropped(dt: number)
		t += dt * (if t < DROP then 1 else WAITS)
		local p = x.from.Position + glide() - UP * fallen()
		-- over onto his back: his face and his hands stay with the lens
		F.Body = CFrame.new(p) * x.from.Rotation:Lerp(BACK, smooth(t / 0.3)) * CFrame.Angles(0, PI * smooth(t / 0.36), 0) * CFrame.Angles(0.08 * sin(11 * t), 0, 0.1 * sin(9 * t))
		local v = SP:PointToObjectSpace(p)
		if t > LIT then
			local k = smooth((t - LIT) / 0.15)
			local down = SP:VectorToObjectSpace((flat * exp(-5 * t) - UP * (10 + 128 * t)).Unit)
			if not lit then
				lit = true
				B.Star(v + SP:VectorToObjectSpace(0.07 * (flat * exp(-5 * t) - UP * (10 + 128 * t))), 15, 0.2) -- it stands where it was lit: where he is when it is largest
				sfx("FireWings", { Volume = 0.6, Pitch = 0.8 })
			end
			fire.Body(0, v + 1.5 * down, down, 1.05, k)
			blaze.CFrame, blazeLight.Brightness = CFrame.new(p + 4 * UP), 3 * k
		elseif t > 0.05 * coughed then -- his wings have nothing left
			coughed += 1
			local side = if coughed % 2 == 0 then 1 else -1
			B.Add("Lump", { v = v + V(2.2 * side, 1.5, 0), vel = V(6 * side, 14, 4), drag = 1.4, size = { 0.3, span(coughed, 0.9, 1.5), 0.1 }, life = 0.5, tone = SMOKE, spin = 0.4 })
		end
	end
	local rel = eye.Position - x.from.Position
	local function dropView(): (CFrame, number) -- the lens goes after him, a little slower
		local p = (F.Body :: CFrame).Position
		local e = x.from.Position + rel * (1 - 0.25 * smooth(t / DROP)) + glide() - UP * (0.62 * fallen())
		return eye.Rotation:Lerp(CFrame.lookAt(e, p).Rotation, smooth(t / 0.3)) + e, fov + (54 - fov) * smooth(t / DROP)
	end

	-- the rest -------------------------------------------------------------------------------------------------------------------
	local cast: Cast? = nil
	local J: any, site: any, clouds = nil, nil, 0
	local shots: { any }, cues: { any }, beats: { any } = {}, {}, {}
	local T0 = 0
	-- a beat of `real` seconds; list = { seconds after its start, sound key | function | shake { amount, seconds }, sound options }; s below = its seconds
	local function beat(name: string, real: number, shot: any, enter: () -> (), step: (s: number, u: number, dt: number) -> (), list: { { any } })
		shot.At = T0
		table.insert(shots, shot)
		table.insert(beats, { name = name, at = T0, len = real, enter = enter, step = step })
		for _, c in list do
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
		T0 += real
	end

	-- 1. out of the storm's eye at the lens, which falls before them; then it stands and they are past it
	local DOWN = V(-0.2, -0.95, -0.2).Unit
	local PLACES = { [0] = V(-4.4, -2.6, 2), V(-17, 4.4, -3), V(9.2, 7.2, -4), V(18, -2.8, -1) } -- in the picture: right, up, toward the lens. Clear of the widest wings (19 studs) and of each other
	local function burn(real: number)
		local SPEED, PASS = 170, real - 0.24
		local t0 = T0
		local TO = V(0.3, -0.34, 0.9).Unit -- from them to the lens
		local RIGHT = UP:Cross(TO).Unit
		local OVER = TO:Cross(RIGHT)
		local FACE = CFrame.lookAt(Vector3.zero, TO)
		local function at(s: number): Vector3
			return DOWN * SPEED * s
		end
		local function lens(): number -- its own second: after PASS it has stopped
			return clamp(film.T - t0, 0, PASS)
		end
		beat("burn", real, { Mm = { 25, 27 }, Hand = 0.8, Roll = { 7, -6 }, Ease = "Out", Cam = function(): Vector3
			local s = lens()
			return SP * (at(s) + TO * (33 - 6 * smooth(s / PASS)))
		end, Look = function(): Vector3
			return SP * (at(lens()) + OVER * 2.2)
		end }, function()
			-- (the one light comes from before them, from one side: behind them they were four black shapes, and who falls with him is what this picture is for)
			A.Shot({ Storm = 0.8, Eye = { -18, 30 }, Sun = { 128, 34 }, Key = 1.4, Shafts = { { V(-60, 130, -90), V(10, -90, 10), 90, 0.6 } }, Near = "fall" })
			B.Cut(true)
			fire.Cut()
			x.pose(FallPoses.fall, 0.02)
			x.wings("ride")
			x.gaze(nil)
			F.Flail = 0.9
			for i = 1, S.Puffs do -- clouds they fall past: behind them and beside them, never before the lens
				S.Puff(i, CFrame.new(at(0.16 * i + 0.1) + RIGHT * (if i % 2 == 0 then 1 else -1) * span(i, 46, 66) - TO * span(i + 5, 34, 74)) * CFrame.Angles(0.2, i, 0.2), span(i + 5, 22, 38), if i % 2 == 0 then PALE else STORM)
			end
			for i = 1, S.Wads do
				local a = i * 1.9
				S.Wad(i, CFrame.new(at(0.07 * i) + RIGHT * 34 * cos(a) + OVER * 20 * sin(a) - TO * span(i, 10, 46)) * CFrame.Angles(i, i, 0), span(i, 3, 8), STORM)
			end
			lampLight.Brightness = 1.1
		end, function(s, u, dt)
			for i = 0, PETS do
				local q = PLACES[i]
				local wide = 1 + 0.5 * (1 - out3(s / 0.4)) -- they come together out of the storm
				local v = at(s) + RIGHT * q.X * wide + OVER * (q.Y + 9 * (wide - 1)) + TO * q.Z + V(sin(3 * s + i), 0.8 * sin(4.3 * s + 2 * i), 0) * 0.5
				if i == 0 then
					me.P = v
					me.R = FACE * CFrame.Angles(rad(-14) + 0.1 * sin(7 * s), 0.12 * sin(5 * s), 0.14 * sin(6 * s))
					blaze.CFrame, blazeLight.Brightness = SP * CFrame.new(v - 3 * TO - 3 * DOWN), 2.4
					fire.Body(0, v - 2.4 * TO - DOWN, DOWN, 1.05)
				elseif petOf[i] then
					pet(i, v, FACE * CFrame.Angles(rad(-10) + 0.14 * sin(8 * s + i), 0.3 * sin(4 * s + 2 * i), 0.24 * sin(6 * s + 1.7 * i)))
					fire.Body(i, v - 2.4 * TO, DOWN, 1.3, smooth((s - 0.07 * i) / 0.12)) -- one after another they burn
				end
			end
			lamp.CFrame = SP * CFrame.new(at(lens()) + TO * 17 + OVER * 9)
		end, {
			{ 0.06, petCry(1, 0.35) }, { 0.3, petCry(3, 0.3) }, { PASS, "WhooshBy", { Volume = 0.6, Pitch = 0.9 } }, { PASS, { 0.8, 0.25 } },
		})
	end

	-- the way down onto the section's plain, in the plain's own space: r = 1 high under the clouds, 0 = where each one lands
	local WAY = { [0] = V(300, 400, 40), V(352, 462, 72), V(270, 480, -20), V(372, 392, 10) }
	local TOP = 2.4 -- the plain's ground over the crater's floor (WakeSets)
	local DIRT: { Color3 } = {}
	local function way(i: number, r: number): Vector3
		return (if i == 0 then site.Player else site.Clouds[i]) + V(0, 2.5, 0) + WAY[i] * r
	end
	local function toPlain() -- the section's plain, under the storm
		B.Cut(true)
		S.Clouds0()
		S.Horizon(-1250)
		fire.Off()
		WakeSets.Visible(true)
		lampLight.Brightness = 0.02
		if env.stage then
			env.stage.Ground() -- its lines of rushing air stand still without wind
		end
	end
	-- the light of the last picture is the pick's: nothing jumps when the clouds close over it
	local LAST = { Storm = 1, Eye = { 0, 17 }, Sun = { -14.4, 19.9 }, Shafts = { { ground(V(10, 74, -120)), ground(V(-4, 2, 2)), 46, 0.55 }, { ground(V(60, 80, -130)), ground(V(26, 2, -20)), 40, 0.4 } },
		Mist = { { ground(V(-90, 6, -44)), ground(V(90, 6, -44)), 20, 0.8 }, { ground(V(-40, 3, -12)), ground(V(44, 3, -12)), 9, 0.5 } }, Near = "plain" }

	-- 2. from the ground, on fire out of the sky: his pets hit first, one after another, nearer and nearer; he comes last (the cut)
	local function strikes(real: number)
		local HIT = { [0] = real + 0.01, 0.34 * real, 0.56 * real, 0.76 * real }
		local SPEED = 0.42
		local list: { { any } } = {}
		for i = 1, PETS do
			table.insert(list, { HIT[i], "HitBoom", { Volume = 0.5, Pitch = 1.2 - 0.07 * i } })
			table.insert(list, { HIT[i], { 1 + 0.2 * i, 0.25 } })
			table.insert(list, { HIT[i], function()
				x.flash(0.1)
				fire.Hit(ground(V(site.Clouds[i].X, TOP, site.Clouds[i].Z)), 1, DIRT)
				dropPet(i) -- it lies in its cloud when the dust has gone
			end })
		end
		beat("ground", real, { Mm = { 26, 24 }, Hand = 0.8, Roll = { 4, -2 }, Ease = "In", Cam = { ground(V(-51, 4.8, 61)), ground(V(-49, 5.6, 56)) }, Look = { ground(V(48, 62, 6)), ground(V(26, 36, 4)), ground(V(4, 17, 2)) } }, function()
			toPlain()
			x.pose(FallPoses.brace, 0.05)
			F.Flail = 0.5
			-- they come down out of the storm's eye
			A.Shot({ Storm = 0.85, Eye = { 66, 36 }, Sun = { 72, 34 }, Shafts = { { ground(V(190, 190, -40)), ground(V(10, 2, 0)), 90, 0.6 } }, Mist = { { ground(V(-30, 5, -60)), ground(V(110, 5, 70)), 22, 0.7 } }, Near = "plain" })
		end, function(s, u, dt)
			for i = 0, PETS do
				local d = s - HIT[i]
				local dir = if d < 0 then -WAY[i].Unit else -UP
				local v = ground(way(i, math.max(-SPEED * d, 0)))
				if i == 0 then
					me.P, me.R = v, CFrame.lookAt(Vector3.zero, dir, UP) * CFrame.Angles(-rad(70), 0, 0) * CFrame.Angles(0, 0, 0.16 * sin(s * 9))
					blaze.CFrame, blazeLight.Brightness = SP * CFrame.new(v - 4 * dir), 1 + 2.5 * u * u
				else
					pet(i, v, CFrame.Angles(3 * s + i, 2.4 * s, 1.6 * s))
				end
				fire.Body(i, v - 2 * dir, dir, if i == 0 then 1.05 else 1.5, if d < 0 then 1 else 1.1 - 0.5 * smooth(d / 0.6)) -- down: its fire stands up where it hit
			end
			S.Heat(math.max(0.5 * fire.Glowing(), 0.55 * u * u))
		end, list)
	end

	-- 3. his own: white, then every layer of it, then slow
	local MIDDLE = V(2, TOP, 3) -- of the crater
	-- what still burns round the crater when the dust has gone; out before the pick
	local EMBERS = { [0] = V(-15, 3.4, -9), V(20, 3.6, -13), V(-17, 3.2, 12), V(6, 3.8, -17) }
	local function impact(real: number)
		beat("impact", real, { Mm = { 24, 22 }, Hand = 0.7, Ease = "Out", Cam = { ground(V(-38, 5, 74)), ground(V(-43, 7, 90)) }, Look = { ground(V(-2, 19, 0)), ground(V(-4, 32, 0)) } }, function()
			WakeSets.Crater(true)
			B.Cut(true)
			fire.Off()
			fire.Crash(ground(MIDDLE), DIRT)
			x.land()
			x.pose(FallPoses.fistDown, 0.01)
			F.Body, F.Flail, F.Breath = nil, 0, 1
			x.hitstop(0.07)
			x.flash(0.7)
			S.Shock(0.1)
			x.shed(14)
			if env.stage then -- two rings of light over the plain, dust off the ground
				local c = x.set * V(2, 3, 2)
				env.stage.Shockwave(c, WHITE:Lerp(site.Cover[3], 0.4), 70, 0.8)
				env.stage.Shockwave(c + UP * 2, RGB(255, 186, 96), 40, 0.5)
				env.stage.Dust(c, RGB(236, 226, 205):Lerp(site.Cover[2], 0.15), 30, 24)
			end
			for i = 1, clouds do -- their black shapes come when the dust has gone
				J.Form(i, 1)
				J.Shape(i, 0)
				J.Bounce(i)
				J.Show(i)
			end
			A.Shot({ Storm = 0.92, Eye = { 26, 25 }, Sun = { 28, 26 }, Mist = { { ground(V(-90, 6, -50)), ground(V(110, 6, -10)), 24, 0.7 } }, Near = "plain", Tint = WHITE:Lerp(look.rift, 0.08) })
		end, function(s, u, dt)
			for i = 1, PETS do -- the three burn on where they lie
				local c = site.Clouds[i]
				fire.Body(i, ground(V(c.X, TOP, c.Z - 2)), -UP, 1.5, 1 - 0.55 * smooth(s / 1.6))
			end
			fire.Body(0, ground(EMBERS[0]), -UP, 1.2, 1 - 0.4 * smooth(s / 1.6))
			local k = fire.Glowing()
			S.Heat(k)
			blaze.CFrame, blazeLight.Brightness = SP * CFrame.new(ground(MIDDLE + V(0, 12, 3))), 5 * k
		end, {
			{ 0, "FallWind", { Stop = true, FadeOut = 0.3 } }, { 0, "HitCrater", { Volume = 1, Big = true } }, { 0.01, { 3, 1 } }, { 0.12, "RockDebris", { Volume = 0.5 } },
		})
	end

	-- smoke off the three clouds, in blocks, until the pick is made
	local smokes, owedSmoke, puffNo = false, 0, 0
	local HAZE = { cold = { RGB(104, 90, 152), RGB(128, 116, 174), RGB(152, 142, 194) } }
	local function smoulder(dt: number)
		if not smokes then
			return
		end
		owedSmoke += dt * PETS * 4.5
		while owedSmoke >= 1 do
			owedSmoke -= 1
			puffNo += 1
			local c = site.Clouds[puffNo % PETS + 1]
			B.Add("Lump", { v = ground(c + V(span(puffNo, -2, 2), 3.6, span(puffNo + 40, -2.4, -0.6))), vel = V(span(puffNo + 80, -0.5, 0.9), span(puffNo + 120, 2.6, 4.4), -0.6), size = { 0.3, span(puffNo + 160, 0.7, 1.35), 0.05 }, grow = 0.55, life = span(puffNo + 200, 1.3, 2), tone = HAZE, spin = 0.12 })
		end
	end

	-- 4. the quiet: down over the crater to him. A fist in the ground, his back going up and down; he sees the clouds and stands up. Its last picture is the pick's
	local function after(real: number)
		local mid = (site.Clouds[1] + site.Clouds[2] + site.Clouds[3]) / 3 + V(0, 2, 0)
		local KNEEL, RISE = 0.34 * real, 0.56 * real
		beat("after", real, { Mm = { 24, 12 / math.tan(rad(site.Fov) / 2) }, Ease = "InOut", Cam = { ground(V(-15, 6.4, 46)), ground(V(-5, 5.4, 28)), ground(site.Pick) },
			Look = { ground(V(-7, 9, -20)), ground(V(-3.4, 5, -6)), ground(site.PickAim) } }, function()
			A.Shot(LAST)
			smokes = true
			fire.Cut()
			blaze.CFrame = SP * CFrame.new(ground(MIDDLE + V(0, 6, 0)))
		end, function(s, u, dt)
			local left = 1 - smooth((u - 0.4) / 0.4)
			if left <= 0.02 then
				fire.Off(true)
			else
				for i = 0, PETS do
					fire.Body(i, ground(EMBERS[i]), -UP, 0.7 * left * span(i + 50, 0.7, 1.2), left)
				end
			end
			smoulder(dt)
			local k = fire.Glowing()
			S.Heat(k)
			blazeLight.Brightness = math.max(3 * k, 1.2 * left)
			F.Breath = 1 - 0.7 * smooth((u - 0.5) / 0.3)
			for i = 1, clouds do
				J.Shape(i, smooth((u - 0.2) / 0.25))
			end
		end, {
			{ KNEEL, function()
				x.gaze(function(): Vector3?
					return x.set * mid
				end)
				x.pose("kneel", 0.25, smooth)
			end }, { RISE, function()
				x.pose(FallPoses.resolve, 0.4, smooth)
				A.Strike(ground(V(96, 150, -330)), ground(V(66, 4, -320)))
			end }, { RISE + 0.05, "CloudCrackle", { Volume = 0.3 } },
		})
	end

	function F.Cast(c: Cast)
		J, site, clouds = c.J, c.site, if c.J then #c.slots else 0
		DIRT[1], DIRT[2] = site.Cover[1]:Lerp(WHITE, 0.14), site.Cover[2]
		for i, s in c.slots do
			local size = tonumber(PetsConfig.Footprint[s.SpeciesId]) or 9
			local d = { SpeciesId = s.SpeciesId, Rarity = (c.rarityOf(tonumber(s.Tier) or 1)), SizeTier = "Normal", Scale = clamp(7 / size, 0.3, 1) }
			local ok, m = pcall(function()
				return pvc.SpawnAerialPet(d, SP * AWAY, 0, { Walk = true, GroundY = SP.Y - 900 })
			end)
			if ok and m then
				pcall(pvc.SetRevealAir, m, true)
				local _, ext = m:GetBoundingBox()
				petOf[i] = { m = m, at = AWAY, mid = 1.2 + 0.45 * ext.Y, tall = ext.Y } -- an airborne pet hangs 1.2 over its pivot
			end
		end
		burn(if c.full then 1.7 else 1.05)
		strikes(if c.full then 0.95 else 0.8)
		local hit = T0
		impact(if c.full then 1.1 else 0.7)
		after(if c.full then 1.7 else 1.05)
		film = Film.new({ Space = SP, Length = T0, Calm = false, Shots = shots, Slow = { { At = hit + 0.14, Speed = 0.24, For = if c.full then 0.45 else 0.2, In = 0.05, Out = 0.2 } }, Cues = cues, Sfx = sfx, Shake = x.shake })
		cast = c
		-- Studio: the running film's shot list for tools/film_lab.py (name, start, length: seconds from the end of the drop, without the crash's slow motion)
		local list = {}
		for _, b in beats do
			table.insert(list, string.format("%s:%.3f:%.3f", b.name, b.at, b.len))
		end
		Players.LocalPlayer:SetAttribute("QAFilmShots", table.concat(list, " "))
	end

	-- the frame ------------------------------------------------------------------------------------------------------------------
	local function rest(d: number, dt: number)
		S.Step(dt)
		A.Step(d)
		fire.Step(d)
		keepBodies()
		local cam = workspace.CurrentCamera
		B.Step(d, if cam then SP:PointToObjectSpace(cam.CFrame.Position) else nil)
	end
	local at, lastT = 0, 0
	function F.Step(dt: number): number
		if t < DROP or not cast then
			local d = if t < DROP then dt else WAITS * dt
			dropped(dt)
			rest(d, dt)
			return d
		end
		film:Step(dt)
		local i = film:Shot()
		if i ~= at then
			at = i
			beats[i].enter()
		end
		local b = beats[i]
		local s, d = film.T - b.at, film.T - lastT
		lastT = film.T
		b.step(s, clamp(s / b.len, 0, 1), d)
		if F.Body then
			F.Body = SP * CFrame.new(me.P) * me.R
		end
		rest(d, dt)
		return d
	end
	function F.View(): (CFrame, number)
		if at == 0 then
			return dropView()
		end
		return film:View()
	end
	function F.Done(): boolean
		return film ~= nil and film.T >= film.Length - 1e-3
	end
	function F.Settle()
		film:Jump(film.Length)
		t, at = DROP, #beats
		for i = 1, PETS do
			dropPet(i)
		end
		toPlain()
		A.Shot(LAST)
		sfx("FallWind", { Stop = true, FadeOut = 0.35 }) -- a loop whose own end the jump passed over
		blazeLight.Brightness = 0
		S.Heat(0)
		WakeSets.Crater(true)
		F.Body, F.Flail, F.Breath = nil, 0, 0.3
		x.land()
		x.pose(FallPoses.resolve, 0.01)
		x.wings("idle")
		for i = 1, clouds do
			J.Form(i, 1)
			J.Shape(i, 1)
			J.Settle(i)
			J.Show(i)
		end
		smokes = true
	end
	function F.Leave()
		film:Stop()
		S.Heat(0)
		blazeLight.Brightness = 0
	end
	function F.Idle(dt: number) -- under the pick: the last smoke goes up, he gets his breath back
		F.Breath = math.max(F.Breath - 0.1 * dt, 0)
		smoulder(dt)
		rest(dt, dt)
	end
	function F.Calm()
		smokes = false
	end
	local gone = false
	function F.Destroy()
		if gone then
			return
		end
		gone = true
		if film then
			F.Leave()
		end
		Players.LocalPlayer:SetAttribute("FilmShot", nil)
		for i = 1, PETS do
			dropPet(i)
		end
		A.Destroy()
		S.Destroy()
		fire.Destroy()
		B.Destroy()
		rig:Destroy()
	end

	Players.LocalPlayer:SetAttribute("FilmShot", 0) -- as Cine/Film numbers its shots: the drop comes before them
	-- the first picture: the storm is there, his wings have nothing left
	x.pose("fallGasp", 0.12, out3)
	x.wings("freefall")
	local function toward(w: Vector3): { number } -- a way in the world as FallAir has it: degrees to the right of the stage's -Z, and up
		local v = SP:VectorToObjectSpace(w.Unit)
		return { math.deg(math.atan2(v.X, -v.Z)), math.deg(math.asin(v.Y)) }
	end
	A.Shot({ Storm = 0.8, Eye = toward(ahead + 0.45 * UP), Sun = toward(UP - 0.7 * ahead + 0.3 * ahead:Cross(UP)), Key = 1.4 })
	sfx("WingFlap", { Volume = 0.3, Pitch = 0.7 })
	sfx("FallWind", { Volume = 0.45 })
	return F
end

return M
