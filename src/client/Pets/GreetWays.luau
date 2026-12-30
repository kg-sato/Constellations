--!strict
-- GreetWays (2026-12-26, owner: "the post reveal cutscene like the one in the intro shouldnt be longer than 3 seconds to get back"): how he
-- and the pets he saved leave the picture of the reveal. It goes on from the reveal's last picture without a cut: they come together,
-- shoot up, the lens turns up after them, and the block clouds of WakeReveal close over it (its header has the whole time line). By turns:
--   1 The arms     a small one leaps into his arms, and up they go
--   2 The back     he jumps on the back of one that can carry him, and it leaps up with him
--   3 The lens     both jump off side by side, one on each side past the lens
--   4 The whirl    it races round him and up, and its wind takes him along
-- After a row (Pets/AllOfThem) the lens is his eyes:
--   1 The flock    they shoot up one after the other, and he is off after them
--   2 The rush     all of them come at him, over his head, and carry him off
-- If the reveal ended with him on its back, or with it in his arms, they stay so. What was seen least comes next, never the same twice
-- running; the player's attribute QAFilmWay = n picks number n in Studio. Reduced Motion has none of it: the clouds fade in.
--   New(o) -> { Step(dt), View() -> CFrame, fov, Name }     o: Pets/RevealFilm, handle.Leave. Positions are the reveal's set space.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local GreetWays = {}

local V = Vector3.new
local WHITE = Color3.new(1, 1, 1)
local TOGETHER, OFF = 0.3, 0.38 -- seconds: they are together; they are off the ground (the clouds begin at 0.45 and are closed at 0.83)
local AIR = 1.2 -- studs PetVisualController lifts a pet in its air gait

local function ramp(a: number, b: number, x: number): number -- 0 at a, 1 at b, soft at both
	x = math.clamp((x - a) / (b - a), 0, 1)
	return x * x * (3 - 2 * x)
end
local function flat(v: Vector3): Vector3
	v *= V(1, 0, 1)
	return if v.Magnitude > 0.05 then v.Unit else V(0, 0, 1)
end

local seen: { [string]: { number } } = {} -- how often each version has been shown in this session
local last: { [string]: number } = {}
local function choose(part: string, suits: { boolean }): number
	local qa = if RunService:IsStudio() then tonumber(Players.LocalPlayer:GetAttribute("QAFilmWay")) else nil
	if qa and suits[qa] then
		return qa
	end
	local shown = seen[part] or table.create(#suits, 0)
	seen[part] = shown
	local n = nil
	for k, ok in suits do
		if ok and k ~= last[part] and (not n or shown[k] < shown[n]) then
			n = k
		end
	end
	n = n or last[part]
	shown[n] += 1
	last[part] = n
	return n
end

function GreetWays.New(o: any): any
	local env, D, pvc = o.Env, o.D, o.Pvc
	local SPACE: CFrame = env.Space
	local from = SPACE:ToObjectSpace(o.View) -- the reveal's last picture
	local eye = from.Position
	local T = 0
	local L: any = {}

	local cues: { { any } } = {}
	local function cue(at: number, fn: () -> ())
		table.insert(cues, { at, fn })
	end
	local function sound(at: number, key: string, volume: number, pitch: number)
		cue(at, function()
			env.Sfx(key, { Volume = volume, Pitch = pitch })
		end)
	end
	sound(0, "ClothRush", 0.35, 1.4)
	sound(OFF, "LaunchWhoosh", 0.7, 1.1)
	sound(OFF, "WingFlapBig", 0.5, 1)
	local function dust(at: Vector3, r: number)
		if at.Y < 1.5 then -- it stands on the ground
			env.Stage.Dust(SPACE * V(at.X, 0.2, at.Z), WHITE, 7, r)
		end
	end

	-- a row: the lens is his eyes ------------------------------------------------------------------------------------------------
	if o.Row then
		local rush = choose("Row", { true, true }) == 2
		L.Name = if rush then "rush" else "flock"
		local list, n = {}, 0
		for _, q in o.Row do
			if q.Model then
				n += 1
				local at = SPACE:ToObjectSpace(q.Model:GetPivot())
				table.insert(list, { Model = q.Model, Home = V(at.X, 0, -q.Size.Z / 2), Tall = q.Size.Y, Side = if at.X < eye.X then -1 else 1, Late = 0.025 * (n % 5) })
			end
		end
		sound(0.02, "CrowdPets", 0.45, 1.15)
		cue(0.16, function()
			for _, q in list do
				pvc.SetRevealAir(q.Model, true)
				pvc.SetRevealLook(q.Model, nil)
				q.Air = true
			end
		end)
		cue(OFF, function()
			for i = 1, #list, 2 do
				dust(list[i].Home, 2.4)
			end
			env.Shake(0.5, 0.2)
		end)
		function L.Step(dt: number)
			T += dt
			while cues[1] and T >= cues[1][1] do
				table.remove(cues, 1)[2]()
			end
			for _, q in list do
				local t = math.max(0, T - 0.16 - q.Late)
				local at: Vector3 = q.Home - V(0, 0.1 * q.Tall * math.sin(math.pi * math.clamp((T - q.Late) / 0.16, 0, 1)), 0) -- a crouch
				if rush then
					local by = V(eye.X + q.Side * (1.5 + 0.35 * math.abs(q.Home.X - eye.X)), eye.Y + 1.6, eye.Z + 4)
					at = at:Lerp(by, math.min(1, 2.6 * t * t)) + V(0, 2.4 * math.sin(math.pi * math.min(1, 2.6 * t * t)), 0)
				else
					at += V(0, (eye.Z - q.Home.Z) * 3.4 * t * t, 2 * t)
				end
				pvc.MoveRevealPet(q.Model, SPACE * CFrame.lookAt(at, at + V(0, 0, 1)) * CFrame.new(0, if q.Air then -AIR else 0, 0), true)
			end
		end
		function L.View(): (CFrame, number)
			local t = math.max(0, T - OFF)
			local up = (if rush then 30 else 45) * t * t - 0.35 * math.sin(math.pi * math.clamp((T - 0.12) / (OFF - 0.12), 0, 1))
			local near = ramp(0, 0.16, T) -- the cards are gone: the lens goes in on them, or they stood small over empty paving
			return SPACE * ((from + V(0, up, 0)) * CFrame.Angles(math.rad(3.5 * near + (if rush then 30 else 24) * ramp(0.2, 0.75, T)), 0, 0)), o.Fov * (1 - 0.3 * near) + 10 * ramp(OFF, 0.8, T)
		end
		table.sort(cues, function(a, b)
			return a[1] < b[1]
		end)
		return L
	end

	-- the two of them --------------------------------------------------------------------------------------------------------------
	local size: Vector3, pet0: CFrame = o.Size, o.At
	local me0: CFrame = if D then D.Place() else CFrame.new(env.Marks.Avatar)
	local tall: number = if D then D.Height else 5.4
	local wide = math.max(size.X, size.Z)
	local seat = (tonumber(o.Pet:GetAttribute("SeatY")) or 0) * (tonumber(o.Pet:GetAttribute("RevealScale")) or 1)
	local rides, held = me0.Y - pet0.Y > 1, pet0.Y - me0.Y > 0.8 -- so the reveal left them
	local n = if rides then 2 elseif held then 1 else choose("Two", { D ~= nil and wide <= 3.4 and size.Y <= 3.6, D ~= nil and seat >= 2 and size.Z >= 4 and seat <= 11, true, wide <= 7 })
	L.Name = ({ "arms", "back", "lens", "whirl" })[n]
	local far = ((me0.Position + pet0.Position) / 2 - eye).Magnitude
	local function rise(t: number): number
		return if t <= 0 then 0 else math.clamp(far, 10, 60) * 4.2 * t * t
	end
	local function act(at: number, name: string, seconds: number)
		cue(at, function()
			if D then
				D.Act(name, seconds)
			end
		end)
	end
	local toPet = flat(pet0.Position - me0.Position)
	local toLens = flat(eye - me0.Position)
	local side = if (pet0.Position - me0.Position):Dot(from.RightVector) < 0 then -1 else 1 -- the pet's, in the picture
	local faced = CFrame.lookAt(Vector3.zero, toPet)
	local me, pet = me0, pet0

	local move: (number) -> ()
	if n == 1 then
		act(0, "openArms", 0.12)
		act(0.22, "hugClose", 0.1)
		act(OFF, "hugAir", 0.12)
		local chest = CFrame.new(0, 0.5 * tall - 0.45 * size.Y, -0.55 - 0.5 * size.Z) * CFrame.Angles(0, math.pi, 0)
		local arc = 0.6 + 0.25 * (pet0.Position - me0.Position).Magnitude
		move = function(t)
			local u = ramp(0.04, TOGETHER, t)
			me = (if held then me0 else me0.Rotation:Lerp(faced, ramp(0, 0.2, t)) + me0.Position) + V(0, rise(t - OFF), 0)
			pet = if held then me * me0:ToObjectSpace(pet0) else pet0:Lerp(me * chest, u) + V(0, arc * 4 * u * (1 - u), 0)
		end
	elseif n == 2 then
		act(0, if rides then "ride" else "leap", 0.12)
		act(0.2, "ride", 0.12)
		local on = CFrame.new(0, seat - 0.45 * tall, -(tonumber(o.Pet:GetAttribute("SeatAhead")) or 0) * (tonumber(o.Pet:GetAttribute("RevealScale")) or 1))
		move = function(t)
			pet = pet0 + V(0, rise(t - OFF) - 0.08 * size.Y * ramp(0.2, OFF - 0.02, t) * (1 - ramp(OFF, OFF + 0.08, t)), 0)
			if rides then
				me = pet * pet0:ToObjectSpace(me0)
			else
				local u = ramp(0.02, TOGETHER, t)
				me = me0:Lerp(pet * on, u) + V(0, math.max(1.5, 0.3 * seat) * 4 * u * (1 - u), 0)
			end
		end
	elseif n == 3 then
		act(0.04, "spring", 0.2)
		act(OFF, "leap", 0.1)
		local near = me0.Position + from.RightVector * V(1, 0, 1) * side * (1.8 + 0.5 * wide)
		local home = if (pet0.Position - me0.Position).Magnitude > 2.6 + 0.6 * wide then V(near.X, pet0.Y, near.Z) else pet0.Position
		local look = CFrame.lookAt(Vector3.zero, toLens)
		local function by(at: Vector3, s: number, half: number, t: number): Vector3 -- past the lens on its own side
			local over = eye + from.RightVector * s * (1.6 + half) + V(0, 2, 0) + toLens * 4
			local u = if t <= 0 then 0 else 4 * t * t
			return at:Lerp(over, u) + V(0, 0.12 * far * math.sin(math.pi * math.min(u, 1)), 0)
		end
		move = function(t)
			me = me0.Rotation:Lerp(look, ramp(0, 0.25, t)) + by(me0.Position, -side, 1, t - OFF)
			local u = ramp(0, TOGETHER, t)
			pet = pet0.Rotation:Lerp(look, u) + by(pet0.Position:Lerp(home, u), side, 0.5 * wide, t - OFF) + V(0, (0.5 + 0.1 * size.Y) * 4 * u * (1 - u), 0)
		end
	else
		act(0, "reachUp", 0.16)
		act(OFF - 0.04, "star", 0.14)
		local d = (pet0.Position - me0.Position) * V(1, 0, 1)
		local a0, r0, r1 = math.atan2(d.X, d.Z), d.Magnitude, 1.4 + 0.5 * wide
		move = function(t)
			local u = math.max(0, t) / 0.6
			local a = a0 + side * 2 * math.pi * 1.7 * u * u * (2 - math.min(u, 1))
			local r = r0 + (r1 - r0) * ramp(0, 0.22, t)
			me = me0 * CFrame.Angles(0, side * 7 * math.max(0, t - OFF), 0) + V(0, rise(t - OFF), 0)
			local at = V(me0.X + r * math.sin(a), pet0.Y + 0.4 * tall * ramp(0.05, 0.5, t) + rise(t - OFF), me0.Z + r * math.cos(a))
			local ahead = CFrame.lookAt(at, at + V(side * math.cos(a), 0.25, -side * math.sin(a)))
			pet = pet0:Lerp(ahead, ramp(0, 0.16, t)).Rotation + at
		end
	end
	sound(0.04, "PetGreet", 0.3, math.clamp(1.4 - 0.07 * size.Y, 0.75, 1.25)) -- the bigger, the deeper
	cue(0, function()
		if D then
			D.Face("laugh")
			D.Wings("fold")
			D.Gaze(function(): Vector3
				return pet.Position + V(0, 0.7 * size.Y, 0)
			end)
		end
		env.PetLook(me0.Position + V(0, 0.8 * tall, 0))
	end)
	cue(if n == 2 or n == 3 then OFF else 0.06, function()
		env.PetAir(true)
	end)
	cue(OFF, function()
		if D then
			D.Wings("beat")
			D.Gaze(nil)
		end
		env.PetLook(nil)
		dust(me.Position, 3)
		if n ~= 1 then
			dust(pet.Position, 2 + 0.3 * wide)
		end
		env.Shake(0.5, 0.2)
	end)
	table.sort(cues, function(a, b)
		return a[1] < b[1]
	end)

	function L.Step(dt: number)
		T += dt
		move(T)
		while cues[1] and T >= cues[1][1] do
			table.remove(cues, 1)[2]()
		end
		if D then
			D.At(me)
		end
		env.PetAt(pet)
	end
	function L.View(): (CFrame, number)
		local k = ramp(OFF - 0.14, OFF + 0.26, T)
		if n == 3 then
			return SPACE * (from * CFrame.Angles(math.rad(20 * k), 0, 0)), o.Fov + 10 * k
		end
		local at = from + V(0, 0.3 * rise(T - OFF), 0)
		return SPACE * at:Lerp(CFrame.lookAt(at.Position, (me.Position + pet.Position) / 2 + V(0, 0.45 * tall, 0)), 0.8 * k), o.Fov + 7 * k
	end
	return L
end

return GreetWays
