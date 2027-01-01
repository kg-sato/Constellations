--!strict
-- RevealRamp (2026-12-21, docs/FILM_PLAN.md film 2; owner: "The reveal for the pet has NONE of the suspense I asked for, I
-- wanted a slow ramp up to reveal what the pet is"): everything before a pet's world opens. The storm from the air, the
-- player leaning in to the cloud, a hand on its crackle; then the knocks from inside, one for every rarity up to the true
-- one and never past it, each with its own shot, its own colour, one note higher and harder than the last; then the cloud
-- shakes itself apart, and the hush: the player's face, one heartbeat, nothing else.
--   Ramp.New(env, short, lead?) -> Film.new options (Shots, Cues, Slow, Length)    Ramp.Step(env, film, dt)    Ramp.End(env)
-- lead = the world's own way in (World.Lead, Common and Rare: owner, 2026-12-27, their films were "way too long"): one picture in
-- place of all this. lead(K) puts in its shots and cues and returns its length; K as RevealWays gets it.
-- A knock is wind-up (the light dies, the crackle climbs), hit (dent, light, sound, stones, the player thrown back) and what
-- is left of it. From Sacred on the first four come fast and the last ones climb in the dark, a shudder a colour.
-- No two ramps in a row are alike: the film's number (env.Take.N) picks what the player does on a knock and after it, which side the
-- cloud is thrown to, whether a soft rap without a colour goes before it, and which of two cameras sees it.
-- Since 2026-12-23 this is one way in of four and its hush one of four (RevealWays has the others, and the turns). The climb is the same
-- for all: the seconds, what a knock sounds like, the light in the cloud. Reduced Motion keeps this one.
local Lighting = game:GetService("Lighting")
local TweenService = game:GetService("TweenService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local PetsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("PetsConfig") :: ModuleScript) :: any
local RevealStage = require((script.Parent :: Instance):WaitForChild("RevealStage") :: ModuleScript) :: any
local RevealSet = require((script.Parent :: Instance):WaitForChild("RevealSet") :: ModuleScript) :: any
local Shine = require(((script.Parent :: Instance).Parent :: Instance):WaitForChild("Flight"):WaitForChild("Shine") :: ModuleScript) :: any
local FXKit = require(((script.Parent :: Instance).Parent :: Instance):WaitForChild("Flight"):WaitForChild("FXKit") :: ModuleScript) :: any

local M = {}

local V = Vector3.new
local WHITE = Color3.new(1, 1, 1)
local STAND = V(-3.6, 0, 1.2) -- a hand away from the cloud
M.STAND = STAND
local LAMP = V(-0.5, 2.9, 1.6) -- the light the cloud throws, before it
local NOTE = { 1, 9 / 8, 5 / 4, 4 / 3, 3 / 2, 5 / 3, 15 / 8, 2, 9 / 4, 5 / 2, 8 / 3, 3, 10 / 3, 15 / 4, 4 } -- the knocks go up a scale

local colorOf: { [number]: Color3 } = {}
for _, r in PetsConfig.Rarities do
	colorOf[r.Tier] = r.Color
end

-- how hard knock k hits, 0..1: Common a rap, Mythic the whole plain
local function power(k: number): number
	return if k <= 6 then 0.16 + 0.14 * (k - 1) else 0.88 + 0.12 * (k - 6) / 7
end
local function smooth(x: number): number
	x = math.clamp(x, 0, 1)
	return x * x * (3 - 2 * x)
end
local function seg(t: number, a: number, b: number): number
	return math.clamp((t - a) / math.max(b - a, 1e-3), 0, 1)
end

-- what the player does on each knock and after it, one of each (owner, 2026-12-22: "Use the salute animation less, have more
-- human expression")
local ACTS: { [number]: any } = {
	{ Hit = { "flinch", "startleJump", "mouthCovered" }, After = { "leanIn", "leanCurious" } },
	{ Hit = { "startleJump", "mouthCovered", "gasp" }, After = { "leanCurious", "leanIn" } }, -- (seen close: no hand before the face)
	{ Hit = { "backAway", "mouthCovered", "handsOnHead" }, After = { "leanIn", "peekFingers" } },
	{ Hit = { "shieldFace" }, After = { "peekFingers", "handsOnHead" } },
	{ Hit = { "shieldFace", "handsOnHead" }, After = { "handsOnHead", "brace2" }, Wings = "open" },
	{ Hit = { "shieldFace", "brace2" }, After = { "peekFingers", "handsOnHead" } },
}
local FAST = { "flinch", "recoil", "startled" } -- no time for more between two quick ones
-- how long the picture of knock 1..6 stands, and when in it the knock comes
M.LEN, M.HIT = { 1.35, 1.15, 1.2, 1.35, 1.55, 1.7 }, { 0.55, 0.42, 0.45, 0.5, 0.5, 0.6 }
-- the knocks are seen from his side: flung out lower, the near sleeve does not hide his face
local LOWER = { LArm = V(math.rad(-28), 0, 0), RArm = V(math.rad(-28), 0, 0), LElbow = V(math.rad(-12), 0, 0), RElbow = V(math.rad(-12), 0, 0) }
local LOW: { [string]: any } = { flinch = LOWER, startleJump = LOWER, startled = LOWER, recoil = LOWER }

-- the green film is light and magical (owner, 2026-12-27: "Remove the eye and tribal music make it more magical and less creepy"): on its way
-- in one music plays whichever way it is, a harp plays the beats, and the drums, the thunder and the chains are left out. What a sound
-- becomes: { key, times its volume }, false = nothing
local MAGIC: { [string]: any } = { BedStorm = { "BedSky", 0.7 }, CloudCrackle = { "CloudCrackle", 0.4 }, Heartbeat = { "HarpNote", 0.9 }, LaunchThump = { "HarpNote", 1.1 },
	RiserLong = { "ChoirSwell", 0.7 }, RiserShort = { "SparkleRise", 0.8 }, HitSub = false, HitThunder1 = false, HitThunder2 = false, BoltStrike = { "CrystalRing", 0.7 }, BoltHold = false, ZapDash = false, ChainRattle = false, RockDebris = false, Whack = false }
local HARP = { 1, 1.122, 1.335, 1.498, 1.782, 1.498, 1.335, 1.122 } -- A B D E G and back: they lie in the music's key
local function soften(cues: { any }): { any }
	local out, plucked = {}, 0
	table.sort(cues, function(a: any, b: any)
		return a.At < b.At
	end)
	for _, c in cues do
		local to = MAGIC[c.Sfx]
		if string.sub(c.Sfx or "", 1, 3) == "Cue" then
			to = { "CueMagic", 1 }
			c.Opts = { FadeIn = 0.5 } -- from its beginning: only bells, the rest of the orchestra joins them as the leaves come
		end
		if to then
			local o = table.clone(c.Opts or {})
			o.Volume = (o.Volume or 1) * to[2]
			if to[1] == "HarpNote" then
				plucked += 1
				o.Volume, o.Pitch = math.clamp(o.Volume, 0.25, 0.75), HARP[(plucked - 1) % #HARP + 1]
			end
			c.Sfx, c.Opts = to[1], o
		elseif to == false then
			c.Sfx = nil
		end
		table.insert(out, c)
	end
	return out
end

local function build(env: any, short: boolean, lead: any?): any
	local S, n = env.Set, env.Tier
	local shots, cues, slow = {}, {}, {}
	local r: any = { beats = {}, flash = 0, p = 0, color = Color3.fromRGB(206, 216, 236), from = STAND, to = STAND, slide = 1, slideFor = 0.3, at = STAND, sky = 0, air = 0,
		place = V(0, 0, 0), dim = 0 } -- where the cloud's ground is, and how much darker the picture (another way in)
	env.Ramp = r
	local N = env.Take.N
	local function pick(list: { any }, k: number): any
		return list[(N + k) % #list + 1]
	end

	-- the points the camera follows, in the world
	local function head(): Vector3
		return env.Avatar.Head()
	end
	local function core(): Vector3
		return env.At(env.Cloud.Core())
	end
	local function both(): Vector3
		return head():Lerp(core(), 0.45) - V(0, 0.4, 0)
	end
	local function near(x: number, y: number, z: number): () -> Vector3 -- a camera that keeps its place beside the player
		return function()
			return env.At(r.at + V(x, y, z))
		end
	end

	local function cue(at: number, c: any)
		c.At = math.max(at, 0)
		table.insert(cues, c)
	end
	local function sfx(at: number, key: string, volume: number, pitch: number?, more: any?)
		local o = more or {}
		o.Volume, o.Pitch = volume, pitch
		cue(at, { Sfx = key, Opts = o })
	end
	local function act(at: number, pose: any, seconds: number, wings: string?)
		cue(at, { Do = function()
			env.Act(pose, seconds, LOW[pose])
			if wings then
				env.Wings(wings)
			end
		end })
	end

	-- one knock at second `at`: tier k's colour, wound up over `wind` seconds
	-- dim = it has its colour, its sound and its blow, but only the cloud's own hollow blinks: the lamp, the storm and the ground stay as they were
	local function knock(at: number, k: number, wind: number, quick: boolean?, dim: boolean?)
		local p, color = power(k), colorOf[k] or WHITE
		table.insert(r.beats, { At = at, Wind = wind, K = k, P = p })
		if not quick then
			sfx(at - wind, "Heartbeat", 0.4 + 0.5 * p, 0.78 + 0.03 * k)
			if (N + k) % 3 == 1 then -- it raps before it knocks
				sfx(at - 0.2, "LaunchThump", 0.22, 1.5)
				cue(at - 0.2, { Do = function()
					env.Cloud.Knock(0.28, 0.5)
				end })
			end
		end
		-- one blow and its note up the scale, no more at once (owner, 2026-12-27: "sfx clutter"); only the true colour's has a horn under it
		sfx(at, "CrystalRing", 0.3 + 0.25 * p, NOTE[k])
		if k < 4 then
			sfx(at, "LaunchThump", 0.45 + 0.5 * p, 1.3 - 0.5 * p)
		else
			sfx(at, "HitBoom", 0.3 + 0.6 * p, 1.08 - 0.12 * p)
			sfx(at + 0.12, "RockDebris", 0.3 + 0.4 * p)
			if not short then -- the frame of the blow holds for an instant
				table.insert(slow, { At = at + 0.015, Speed = 0.12, For = 0.06, In = 0.01, Out = 0.06 })
			end
		end
		if k >= 5 and k == n then
			sfx(at, "HitBraam", 0.5 + 0.4 * p, 1)
		end
		cue(at, { Shake = { 0.25 + 1.5 * p, 0.24 + 0.34 * p }, Do = function()
			r.tone, r.blink = color, 1
			if not dim then
				r.color, r.p, r.flash, r.lit = color, p, 1, true
			end
			r.wide = not short and (k == 5 or k == 6) -- the two seen from far off: the same flash would burn the plain white
			env.Cloud.Bolts()
			env.Cloud.Lift(0.14 * k)
			env.Cloud.Knock(0.4 + 0.6 * p, 0.4 + 2.4 * p)
			local way = pick({ 0, 1, -1 }, k)
			if way ~= 0 then
				env.Cloud.Side(way)
			end
			env.Punch(if dim then 0.03 else 0.04 + 0.1 * p)
			if not dim then
				env.Flash(color, 0.03 + 0.2 * p)
			end
			S.Pebbles(0.3 + 2.4 * p)
			local ground = env.At(r.place + V(0, 0.25, 0))
			RevealStage.Dust(ground, color:Lerp(WHITE, 0.3), if k > 6 then 5 else math.floor(4 + 9 * p), 1.6 + 5 * p, 0.35) -- (never so much that it hides what stands in the cloud)
			for i = 1, if dim then 0 else k - 2 do -- the storm answers from further and further round
				S.Strike(color, (k * 67 + i * 74) % 360, 0.35 + 0.65 * p)
			end
			if k >= 4 and not dim then
				RevealStage.Shockwave(ground, color, 6 + 26 * p, 0.4 + 0.35 * p)
				for i = 1, math.min(k - 2, 4) do -- it strikes out at the ground and the stones round it (few and thick: six thin ones were scribbles)
					local a = i * 2.4 + k
					local d = (7 + 5 * (i % 3)) * (0.7 + 0.6 * p)
					RevealStage.Bolt(core(), env.At(r.place + V(d * math.sin(a), 0.2, -d * math.cos(a))), color, 0.5 + 0.9 * p)
				end
			end
			if k >= 5 and not dim then
				S.Wave(color, p, 240 + 80 * p)
			end
			-- thrown back toward the place it watches the opening from
			r.from, r.to, r.slide = r.at, if lead then env.Marks.Avatar else STAND:Lerp(env.Marks.Avatar, (math.min(k, n) / n) ^ 1.4), 0
			r.slideFor = 0.2 + 0.25 * p
			env.Tremble(0.25 + 0.6 * p)
		end })
		if lead then
			return
		end
		if r.way then
			r.way.Hit(at, k, quick)
			return
		end
		local a = ACTS[math.min(k, 6)]
		act(at + 0.02, pick(if quick then FAST else a.Hit, k), 0.1, a.Wings)
		if not quick then
			act(at + 0.55, pick(a.After, k), 0.4, if a.Wings then "fold" else nil) -- and back again
			if k <= 3 then
				cue(at + 0.04, { Do = function()
					env.Mark("shock")
				end })
			end
		end
	end

	-- the climb in the dark, for a pet rarer than Mythic: a shudder a colour, then the hardest knock of all; the second of that one
	local function dark(t: number): number
		local step = 0.36 - 0.012 * (n - 7)
		local hardest = t + 0.55 + step * (n - 7)
		for k = 7, n - 1 do
			local at = t + 0.55 + step * (k - 7)
			cue(at, { Shake = { 0.4 + 0.08 * (k - 6), 0.25 }, Do = function()
				r.color, r.flash, r.p = colorOf[k] or WHITE, 0.5, 0.45
				r.tone = r.color
				env.Cloud.Bolts()
				env.Cloud.Knock(0.3, 1.2)
				env.Punch(0.02)
			end })
			sfx(at, "CrystalRing", 0.45, NOTE[k])
			sfx(at, "HitSub", 0.3 + 0.05 * (k - 6), 1.1)
		end
		knock(hardest, n, 0.3)
		return hardest
	end
	-- the sixth knock is seen from the far end of the plain, whichever way in it is (2026-12-29: until it came he was a black speck in empty blue):
	-- lightning in the wall behind them, a light round the cloud
	local function afar(t: number)
		for i, at in { t + 0.04, t + 0.36 } do
			cue(at, { Do = function()
				S.Strike(r.color, if i == 1 then 8 else 346, 0.55)
			end })
		end
		local lamp: Part?, halo: any = nil, nil
		cue(t, { Do = function()
			local p = Instance.new("Part")
			p.Name, p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = "FarLight", true, false, false, false, false
			p.Transparency, p.Size, p.CFrame, p.Parent = 1, V(0.2, 0.2, 0.2), env.AtCF(CFrame.new(env.Cloud.Core() + V(0, 2.5, -5))), env.Folder
			lamp, halo = p, Shine.Halo(p, { Color = r.color:Lerp(WHITE, 0.2), Size = 30, Alpha = 0.7 })
		end })
		cue(t + M.HIT[6], { Do = function()
			if halo then
				halo.Color(colorOf[6]:Lerp(WHITE, 0.2))
			end
		end })
		cue(t + M.LEN[6] - 0.02, { Do = function()
			if lamp then
				lamp:Destroy()
			end
		end })
	end
	-- it shakes itself apart, from second t to the hush; gives back the second of the hush
	local function apart(t: number): number
		local len = 0.95 + 0.13 * math.min(n, 7)
		r.shakeAt, r.hushAt = t, t + len
		cue(t, { Do = function()
			env.Tremble(1)
		end })
		sfx(math.max(0, t + len - 4), "RiserLong", 0.55 + 0.4 * power(n), 1, { Land = math.min(4, t + len) })
		local beat, gap = t + 0.05, 0.42
		while beat < t + len - 0.08 do -- the heartbeats run together
			sfx(beat, "Heartbeat", 0.5 + 0.4 * seg(beat, t, t + len), 0.85 + 0.5 * seg(beat, t, t + len))
			beat += gap
			gap = math.max(0.12, gap * 0.76)
		end
		for i = 1, 3 do
			sfx(t + len * i / 4, "CloudCrackle", 0.4 + 0.12 * i, 0.9 + 0.2 * i)
		end
		return t + len
	end
	-- the short climb: the knocks one on the other, the fourth in a picture of its own; the second of the hush
	local function rush(fourth: (at: number) -> ()): number
		local gap = if n <= 6 then 0.31 else 0.31 - 0.13 * (n - 6) / 7
		local t, lit = 0.7, -1
		local last = t + gap * (n - 1)
		for k = 1, n do
			if k == 4 then
				fourth(t - 0.06)
			end
			-- above Mythic they come up to six a second: only knocks half a second apart (by the clock: this film runs a little faster than it is
			-- written) light up the picture, or it flickers: two flashes a second, three are the limit (tools/flash_check.py). The last one always does
			local dim = n > 6 and k < n and (t - lit < 0.6 or last - t < 0.6)
			knock(t, k, if dim then 0.01 else math.min(0.2, gap * 0.7), k > 1, dim)
			lit = if dim then lit else t
			t += gap
		end
		r.shakeAt, r.hushAt = t - gap, t + 0.12
		sfx(math.max(0, r.hushAt - 1.5), "RiserShort", 0.5 + 0.4 * power(n), 1, { Land = math.min(1.5, r.hushAt) })
		return r.hushAt
	end

	if lead then
		r.shakeAt, r.hushAt = 1e6, 1e6
		r.from, r.to, r.at = env.Marks.Avatar, env.Marks.Avatar, env.Marks.Avatar -- he stands where the world finds him
		return { Shots = shots, Cues = cues, Slow = slow, Length = lead({ env = env, r = r, n = n, short = short, shots = shots, cue = cue, sfx = sfx, act = act, knock = knock, head = head, core = core }) }
	end

	-- another way in, and another held breath
	local found = not env.Calm and (script.Parent :: Instance):FindFirstChild("RevealWays")
	local Ways = if found then require(found :: ModuleScript) :: any else nil
	local way, hush = 1, 1
	if Ways then
		way, hush = Ways.Turn(env)
	end
	local function last(at: number, len: number)
		if hush == 1 then
			M.hush(env, shots, cues, at, len, near, head)
		else
			Ways.Hush(env, hush, at, len, shots, cue, sfx)
		end
	end
	if way > 1 then
		local length = Ways.Build(way, { env = env, r = r, n = n, short = short, shots = shots, cue = cue, sfx = sfx, act = act, knock = knock,
			dark = dark, afar = afar, apart = apart, rush = rush, last = last,
			head = head, core = core, power = power, colorOf = colorOf, NOTE = NOTE, LEN = M.LEN, HIT = M.HIT })
		return { Shots = shots, Cues = cues, Slow = slow, Length = length }
	end

	-------------------------------------------------------------------------------------------------- the short climb
	if short then
		table.insert(shots, { At = 0, Mm = { 35, 40 }, Hand = 0.4, Cam = { V(4.2, 3.2, 14.5), V(1.6, 2.9, 10.9) }, Look = both,
			Grade = { Tint = Color3.fromRGB(226, 234, 255), Contrast = 0.12, Saturation = -0.08 } })
		act(0, "leanIn", 0.01)
		sfx(0, "BedStorm", 1)
		local hushAt = rush(function(at: number) -- from Epic on the camera drops to the ground for the hard ones
			table.insert(shots, { At = at, Mm = 28, Hand = 0.5, Cam = if env.Calm then { V(4, 0.7, 8.6) } else { V(2.4, 0.5, 6.4), V(1.2, 0.45, 4.7) }, Look = { V(-1.2, 3.4, -0.4) } })
		end)
		last(hushAt, 0.55)
		return { Shots = shots, Cues = cues, Slow = slow, Length = hushAt + 0.55 }
	end

	-------------------------------------------------------------------------------------------------- the whole climb
	-- out of the dark the storm from the air: the player and one spark of light in the middle of the plain
	local way = env.Either(1, -1)
	table.insert(shots, { At = 0, Mm = { 20, 23 }, Cam = { V(60 * way, 118, 214), V(38 * way, 78, 158), V(28 * way, 50, 114) }, Look = { V(0, 16, -34), V(0, 4, 0) },
		Grade = { Tint = Color3.fromRGB(222, 230, 255), Contrast = 0.12, Saturation = -0.12, In = 0.05 } })
	sfx(0, "BedStorm", 1)
	sfx(0, "CueDread", 0.9, 1, { FadeIn = 1.2 })
	sfx(0.35, "WhooshLow", 0.5)
	r.air = 2.1
	cue(0.72, { Do = function() -- black, and the first lightning is what shows the place
		env.Veil(0)
		S.Strike(Color3.fromRGB(206, 222, 255), 24, 0.9)
		r.sky = 1
	end })
	cue(0.86, { Do = function()
		r.sky = 0.8
	end })
	sfx(0.86, "HitThunder2", 0.5, 0.85)
	cue(1.6, { Do = function()
		S.Strike(Color3.fromRGB(206, 222, 255), 318, 0.7)
		r.sky = 0.7
	end })
	act(0, "stand", 0.01)
	local t = 2.1
	-- over the shoulder: it leans in
	table.insert(shots, { At = t, Mm = 30, Hand = 0.35, Soft = 0.2, Cam = { V(-6.8, 2.6, 10.2), V(-4.6, 3, 8.2) }, Look = { V(-2, 3.5, 0), V(-1.7, 3.2, 0) } })
	act(t - 0.1, env.Either("leanIn", "leanCurious"), 0.9)
	sfx(t + 0.2, "CloudCrackle", 0.35, 1)
	sfx(t + 0.5, "Heartbeat", 0.45, 0.75)
	cue(t + 0.7, { Do = function() -- the engine gives ground this close its full light about now, in one step: lightning covers it
		S.Strike(Color3.fromRGB(206, 222, 255), 50, 0.5)
		r.sky = 0.4
	end })
	t += 1.4
	-- the hand on the cloud: static jumps to the fingers
	table.insert(shots, { At = t, Mm = { 58, 66 }, Hand = 0.25, Soft = 0.35, Look = function()
		return env.Avatar.Hand():Lerp(core(), 0.4)
	end, Cam = { function()
		return env.Avatar.Hand() + env.Space:VectorToWorldSpace(V(1.5, 0.7, 7.4))
	end, function()
		return env.Avatar.Hand() + env.Space:VectorToWorldSpace(V(1, 0.4, 6.4))
	end } })
	act(t - 0.45, "touch", 0.4)
	for i, at in { 0.08, 0.3, 0.42, 0.62 } do
		cue(t + at, { Do = function()
			RevealStage.Bolt(core(), env.Avatar.Hand(), Color3.fromRGB(196, 216, 255), 0.3)
			env.Cloud.Bolts()
			r.flash = math.max(r.flash, 0.12 * i)
		end })
	end
	sfx(t + 0.08, "CloudCrackle", 0.6, 1.2)
	t += 0.8

	local function shot(at: number, o: any)
		o.At = at
		table.insert(shots, o)
	end
	local own: { [number]: any } = {
		-- grey: both of them, the jolt seen whole, from either side
		{ Shot = { Mm = { 42, 47 }, Hand = 0.3, Cam = { V(3.6, 3.2, 15.6), V(2.2, 3, 13.6) }, Look = both },
			Other = { Mm = { 40, 46 }, Hand = 0.3, Cam = { V(9.8, 4.6, 11), V(8.2, 3.7, 9.8) }, Look = both } },
		-- green: past the cloud into the face, or up at him
		{ Shot = { Mm = { 60, 70 }, Hand = 0.35, Soft = 0.25, Cam = { V(5.6, 3.1, 4.4), V(4.7, 3.2, 3.7) }, Look = head },
			Other = { Mm = { 78, 92 }, Hand = 0.35, Soft = 0.25, Roll = { -6, 3 }, Cam = { V(6.6, 2, 5), V(5.2, 2.4, 4) }, Look = head } },
		-- blue: from the ground, the storm's roof over them, or from right above
		{ Shot = { Mm = 28, Hand = 0.45, Cam = { V(2.6, 0.55, 6.6), V(1.7, 0.5, 5.3) }, Look = { V(-1.4, 3.7, -0.4), V(-1.6, 4, -0.4) } },
			Other = { Mm = 32, Hand = 0.45, Cam = { V(2.5, 12, 10.5), V(1.4, 10, 8.4) }, Look = { V(-1.6, 1.6, 0), V(-1.8, 2, 0) } } },
		-- violet: running round them, thrown off its feet
		{ Shot = { Mm = 35, Hand = 0.8, Roll = { 2, -4 }, Cam = { V(10, 3.2, 9.5), V(4.5, 2.4, 13), V(-2, 2.8, 13.4) }, Look = both },
			Other = { Mm = 35, Hand = 0.8, Roll = { -2, 4 }, Cam = { V(-10, 2.6, 10.6), V(-3, 2.4, 13.4), V(5, 3, 12.6) }, Look = both } },
		-- gold: up and up, the light running out over the plain
		{ Shot = { Mm = 24, Hand = 0.2, Ease = "In", Cam = { V(6, 9, 15), V(9, 30, 34), V(10, 66, 58) }, Look = { V(-1, 2, 0), V(0, 0, -10) } },
			Other = { Mm = 24, Hand = 0.2, Ease = "In", Cam = { V(-9, 9, 14), V(-13, 30, 32), V(-15, 64, 56) }, Look = { V(-1, 2, 0), V(0, 0, -10) } } },
		-- rose: from the far end of the plain, the storm itself lit up
		{ Shot = { Mm = { 20, 22 }, Hand = 0.15, Cam = { V(-26, 9, 186), V(-17, 6.5, 146) }, Look = { V(0, 50, 0), V(0, 40, 0) } },
			Other = { Mm = { 20, 22 }, Hand = 0.15, Cam = { V(24, 10, 190), V(16, 7, 150) }, Look = { V(0, 50, 0), V(0, 40, 0) } } },
	}
	local first = 1
	if n > 6 then -- a pet this rare races through the common colours
		first = 5
		shot(t, { Mm = { 45, 55 }, Hand = 0.5, Cam = { V(4.4, 3.2, 14.8), V(1.6, 2.9, 11.2) }, Look = both })
		for k = 1, 4 do
			knock(t + 0.1 + 0.4 * k, k, 0.24, k > 1)
		end
		t += 2.15
	end
	for k = first, math.min(n, 6) do
		local o = own[k]
		if k == 6 then
			afar(t)
		end
		shot(t, if (N // 2 + k) % 2 == 0 then o.Shot else o.Other)
		knock(t + M.HIT[k], k, math.min(M.HIT[k] - 0.04, 0.5))
		t += M.LEN[k]
	end
	if n > 6 then
		-- creeping in on the cloud
		shot(t, { Mm = { 60, 90 }, Hand = 0.4, Soft = 0.15, Cam = { V(-0.6, 2.9, 10.5), V(-0.2, 2.5, 6.4) }, Look = core })
		t = dark(t) + 0.95
	end

	-- it shakes itself apart: in on the cloud until it fills the picture, the player's hands at its edge
	shot(t, { Mm = { 34, 62 }, Ease = "In", Hand = 0.55, Roll = { 0, -5 }, Cam = { V(-2.6, 1.3, 9.8), V(-0.8, 1.9, 7.6) }, Look = core })
	act(t, "peekFingers", 0.35)
	t = apart(t)
	last(t, 1.05)
	return { Shots = shots, Cues = cues, Slow = slow, Length = t + 1.05 }
end

function M.New(env: any, short: boolean, lead: any?): any
	local o = build(env, short, lead)
	if env.Rarity == "Uncommon" then
		env.Ramp.glad = 0.22
		o.Cues = soften(o.Cues)
	end
	return o
end

-- the held breath: the face alone, one heartbeat, and at the very end a thread of light
function M.hush(env: any, shots: { any }, cues: { any }, at: number, len: number, near: any, head: () -> Vector3)
	table.insert(shots, { At = at, Mm = 85, Hand = 0.12, Soft = 0.3, Cam = { near(8.6, 4.9, 4.4), near(7.7, 4.9, 3.7) }, Look = function()
		return head() - V(0, 0.25, 0)
	end })
	table.insert(cues, { At = at - 0.04, Do = function() -- in the pose before the cut, or a wing on its way fills the first frames
		env.Act("hush", 0)
		env.Wings("fold", true)
	end })
	table.insert(cues, { At = at, Sfx = "Hush", Opts = { For = len, To = 0.03 }, Do = function()
		env.Tremble(0.3)
		env.Face("wince")
		env.Mark("sweat")
		env.Plain.Rain(0.35)
	end })
	table.insert(cues, { At = at + math.min(0.3, len * 0.4), Sfx = "Heartbeat", Opts = { Volume = 0.8, Pitch = 0.7, Over = true } })
	table.insert(cues, { At = at + len * 0.6, Do = function()
		env.Face("awe")
		env.Tremble(0)
	end })
end

function M.Step(env: any, film: any, dt: number)
	local r, S, T = env.Ramp, env.Set, film.T
	if not r.lamp then -- the light the cloud throws on whoever stands before it and on the ground
		local p = Instance.new("Part")
		p.Name, p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = "KnockLamp", true, false, false, false, false
		p.Transparency, p.Size = 1, V(0.2, 0.2, 0.2)
		p.CFrame = env.AtCF(CFrame.new(LAMP))
		p.Parent = env.Folder
		local l = Instance.new("PointLight")
		l.Shadows = false
		l.Parent = p
		r.lamp = l
	end
	if T >= r.hushAt and not r.held then -- the hush begins: another way in puts everything back, another held breath sets its own
		r.held = true
		if r.way then
			r.lamp.Parent.CFrame = env.AtCF(CFrame.new(LAMP))
			r.way.Back()
			r.from, r.to, r.slide = env.Marks.Avatar, env.Marks.Avatar, 1
		end
		if r.hold then
			r.hold()
		end
	end
	r.flash = if r.flash < 0.004 then 0 else r.flash * math.exp(-dt * 3.8)
	r.blink = (r.blink or 0) * math.exp(-dt * 3.8)
	local wind = 0
	for _, b in r.beats do
		if T < b.At then
			wind = smooth(seg(T, b.At - b.Wind, b.At))
			break
		end
	end
	local shake = smooth(seg(T, r.shakeAt, r.hushAt)) * (if T >= r.hushAt then 0 else 1)
	local hush = smooth(seg(T, r.hushAt, r.hushAt + 0.12))
	local thread = smooth(seg(T, film.Length - 0.3, film.Length)) * hush
	local far = 1 - smooth(seg(T, r.air - 0.3, r.air)) -- seen from the air the cloud is the one light on the plain (a lamp does not show from there)
	local calm = if FXKit.calm() then 0.5 else 1 -- Reduce Shakes: the flash at half
	-- the cloud
	local rest = if r.lit then 0.16 + 0.3 * r.p else 0.2
	local bright = math.clamp(rest * (1 - 0.75 * wind) + math.max(r.flash, 0.6 * r.blink) + 0.85 * shake + 0.6 * far, 0, 1) * (1 - 0.85 * hush) + 0.4 * thread + (r.ember or 0) * hush
	env.Cloud.Show(r.tone or r.color, bright)
	-- the black shape inside shows only in a flash, a blink at a time
	env.Cloud.Shape(if hush == 0 and (r.flash > 0.3 or shake > 0.1 and math.noise(T * 8.3, 2.7) > 0) then 1 else 0)
	env.Cloud.Knock(0, 0.7 * wind + 3.2 * shake)
	local open = math.max(r.flash * (0.35 + 0.65 * r.p), shake) * (1 - hush)
	env.Cloud.Leak(if hush > 0.5 then 1 else 2 + math.floor(12 * math.max(open, 0.8 * far)), 1.8 + 8 * r.p * r.flash + 7 * shake + 5 * thread + 11 * far, math.clamp(1.1 * open + 0.8 * thread + (0.65 + 0.2 * math.sin(T * 7)) * far, 0, 1))
	-- its light on the player, the plain and the storm
	local lamp: PointLight = r.lamp
	lamp.Color = RevealSet.LampColor(r.color):Lerp(WHITE, 0.15 * r.flash)
	lamp.Range = math.clamp((r.reach or 10) + 50 * r.p * r.flash + 14 * shake, 6, 60)
	lamp.Brightness = (0.5 + 0.5 * r.p + (r.fire or 0)) * (1 - 0.8 * wind) * (1 - 0.55 * hush) + ((1.6 + 3.4 * r.p) * (if r.wide then 0.4 else 0.75) * r.flash * calm + 2.2 * shake) * (r.soft or 1) + 2.6 * thread
	S.Glow(r.color, math.clamp(r.p ^ 1.6 * (0.08 + 0.92 * r.flash) + 0.35 * shake * r.p, 0, 1) * (1 - hush))
	S.Still = hush > 0.02 or wind > 0.35 -- the sky goes dark with everything else before a blow and in the hush
	-- the picture itself breathes: dark before a blow, and nearly night in the hush
	r.sky *= math.exp(-dt * 7)
	Lighting.ExposureCompensation = calm * (1.1 * r.sky - 0.45 * wind + 0.35 * r.flash * r.p - 0.35 * hush + 0.2 * shake) + r.dim + (r.glad or 0)
	r.clock = T
	if r.way and T < r.hushAt then -- another way in moves him and the cloud itself
		r.way.Move(T, dt)
		lamp.Parent.CFrame = env.AtCF(CFrame.new(r.lampAt or LAMP))
		return
	end
	-- the player, thrown back a little further by each knock, its eyes on the cloud
	r.slide = math.min(1, r.slide + dt / r.slideFor)
	r.at = r.from:Lerp(r.to, 1 - (1 - r.slide) ^ 3)
	env.AvatarAt(CFrame.lookAt(r.at, V(0, r.at.Y, 0)))
	if r.held and r.still then
		r.still(T - r.hushAt, dt)
	end
end

-- the hush is over (or the film was skipped before it): the world has the light and the cloud from here on
function M.End(env: any)
	local r = env.Ramp
	if r and r.way and not r.held then
		r.held = true
		r.way.Back()
		env.Act("hush", 0)
	end
	if r and r.after then -- what another held breath leaves
		r.after()
		r.after = nil
	end
	if r and r.lamp then -- it dies away over the cut: gone at once, the world's first picture alone was lit by it
		local holder = r.lamp.Parent
		TweenService:Create(r.lamp, TweenInfo.new(0.4, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Brightness = 0 }):Play()
		r.lamp = nil
		task.delay(0.45, function()
			holder:Destroy()
		end)
	end
	Lighting.ExposureCompensation = 0
	env.Tremble(0)
	env.Cloud.Leak(0, 1, 0)
	env.AvatarAt(CFrame.lookAt(env.Marks.Avatar, V(0, 0, 0)))
end

return M
