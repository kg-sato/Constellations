--!nocheck
-- Cine/FrostIntro (owner, 2026-12-24: "make a short cutscene revealing the special event going on currently"; docs/FROSTFALL.md): the film
-- that opens Frostfall for a player, once a season, the first time he stands in the hub while it runs.
--   The first flake settles on the bend of his wing, beside his cheek. He hears bells and flicks it back into the sky, where it turns into
--   Boreas' sleigh: it races in through the gate, comes down hard, skids broadside to its place and throws a wave of snow over him and the
--   lens. The snowman merchant tugs at the sheet over his goods, three times: the Frost Mammoth, the pet in the ice, the Olympus Potion. The
--   mammoth has showered itself with snow, and its sneeze sends him over the lawn on his belly up to the lens. Behind him the name comes down.
--     Play() -> film | nil      now, from where he stands and back to it; nil = not now. Test: tools/film_lab.py frostintro
--     Start(State, playing)     Cinematics: waits for its moment; playing() = another scene runs
-- The place is measured as for the films of the sky events (Cine/EventFilm.Measure), the kit is theirs (Cine/EventWays.With). The sleigh is a
-- copy of the stand's model; the real stand is out of sight until the film goes back to the player's own picture. Reduced Motion: six
-- still pictures, each at the second of STILL.
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local FlightFilm = require(script.Parent:WaitForChild("FlightFilm"))
local CloudWall = require(script.Parent:WaitForChild("CloudWall"))
local Flight = script.Parent.Parent:WaitForChild("Flight")
local FXKit = require(Flight:WaitForChild("FXKit"))
local BodyPose = require(Flight:WaitForChild("BodyPose"))
local Config = ReplicatedStorage:WaitForChild("Config")
local EventsConfig = require(Config:WaitForChild("EventsConfig"))
local WorldConfig = require(Config:WaitForChild("WorldConfig"))
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))

local FrostIntro = {}

local V, CF, ANG, RGB, rad = Vector3.new, CFrame.new, CFrame.Angles, Color3.fromRGB, math.rad
local U, WHITE = Vector3.yAxis, Color3.new(1, 1, 1)
local COLD = { Brightness = 1.9, OutdoorAmbient = RGB(132, 150, 190), Ambient = RGB(98, 112, 146), Bloom = 0.2 }
local SNOWY = { Brightness = 1.45, OutdoorAmbient = RGB(104, 126, 182), Ambient = RGB(78, 96, 146), Bloom = 0.12 } -- no brighter: snow, ice and his pale hair must keep their shapes
local AMBER = RGB(255, 190, 84)

-- film seconds
local CATCH, HEARS, FLICK = 0.66, 0.9, 1.07
local STAGE, TOUCH, STOP = 1.3, 2.1, 2.58 -- before the sleigh's place; it comes down, it stands
local FRONT, ASIDE, WIDE, HOME, L = 2.9, 4.1, 5.2, 7.3, 7.72
local TUGS = { 3.17, 3.7, 4.36 }
local CHOO, WORD, DAYS = 5.62, 5.7, 5.98
local SLOW = { At = 2.54, Speed = 0.28, For = 0.3, In = 0.06, Out = 0.1 }
local LATE = (1 - SLOW.Speed) * (SLOW.For + (SLOW.In + SLOW.Out) / 2) -- how much longer the slow beat makes it
local STILL = { 0.85, 2.88, 4.05, 5.1, 6.8, L }

local POSES = { -- degrees; the kit makes each of them a "way..." pose
	Catch = { Waist = V(2, 16, 4), LArm = V(14, 0, -30), LElbow = V(44), RArm = V(-26, 0, 22), RElbow = V(28), LLeg = V(4, 0, -6), RLeg = V(-4, 0, 7) },
	Close = { RootDrop = V(0.05), Waist = V(-15, 20, 6), LArm = V(44, 0, 12), LElbow = V(92), RArm = V(-34, 0, 20), RElbow = V(34), LLeg = V(16, 0, -7), LKnee = V(-26), RLeg = V(8, 0, 8), RKnee = V(-14) },
	Hear = { Root = V(3), Waist = V(9), LArm = V(10, 0, -36), LElbow = V(56), RArm = V(10, 0, 36), RElbow = V(56), LLeg = V(2, 0, -5), RLeg = V(-2, 0, 5) },
	Toss = { Waist = V(12, -14, -6), LArm = V(-20, 0, -34), LElbow = V(22), RArm = V(40, 0, 52), RElbow = V(34), LLeg = V(-6, 0, -8), RLeg = V(10, 0, 8), RKnee = V(-12) },
	Stare = { Waist = V(10), LArm = V(-8, 0, -26), LElbow = V(30), RArm = V(6, 0, 24), RElbow = V(40), LLeg = V(4, 0, -9), RLeg = V(-4, 0, 9) },
	Whoa = { Root = V(10), RootDrop = V(0.06), Waist = V(14), LArm = V(64, 0, -40), LElbow = V(30), RArm = V(64, 0, 40), RElbow = V(30), LLeg = V(34, 0, -10), LKnee = V(-34), RLeg = V(-16, 0, 9), RKnee = V(-18) },
	Duck = { Root = V(-26), RootDrop = V(0.52), Waist = V(-38), Neck = V(-18), LArm = V(66, 0, -14), LElbow = V(8), RArm = V(132, 0, -30), RElbow = V(104), LLeg = V(104, 0, -12), LKnee = V(-118), RLeg = V(38, 0, 12), RKnee = V(-104) },
	Hop = { Waist = V(12), LArm = V(74, 0, -58), LElbow = V(46), RArm = V(74, 0, 58), RElbow = V(46), LLeg = V(52, 0, -14), LKnee = V(-74), RLeg = V(30, 0, 14), RKnee = V(-64) },
	Pane = { Root = V(-18), RootDrop = V(0.2), Waist = V(-26), LArm = V(30, 0, -16), LElbow = V(84), RArm = V(104, 0, 14), RElbow = V(38), LLeg = V(52, 0, -8), LKnee = V(-62), RLeg = V(14, 0, 9), RKnee = V(-44) },
	Knock = { Root = V(-18), RootDrop = V(0.2), Waist = V(-26), LArm = V(56, 0, -12), LElbow = V(66), RArm = V(104, 0, 14), RElbow = V(38), LLeg = V(52, 0, -8), LKnee = V(-62), RLeg = V(14, 0, 9), RKnee = V(-44) },
	Awe = { Root = V(5), Waist = V(13), LArm = V(24, 0, -44), LElbow = V(34), RArm = V(24, 0, 44), RElbow = V(34), LLeg = V(14, 0, -8), LKnee = V(-14), RLeg = V(-10, 0, 8), RKnee = V(-6) },
	Belly = { Waist = V(22), LArm = V(120, 0, -50), LElbow = V(20), RArm = V(120, 0, 50), RElbow = V(20), LLeg = V(-12, 0, -14), LKnee = V(-20), RLeg = V(-16, 0, 14), RKnee = V(-34) },
	Prop = { Waist = V(36), LArm = V(70, 0, 22), LElbow = V(86), RArm = V(70, 0, -22), RElbow = V(86), LLeg = V(-6, 0, -10), LKnee = V(-52), RLeg = V(-6, 0, 10), RKnee = V(-52) },
}
local known = false

local function running(t)
	local a, b = math.sin(17 * t), math.cos(17 * t)
	return { Waist = V(-0.25), Neck = V(0.1), LLeg = V(0.95 * a), RLeg = V(-0.95 * a), LKnee = V(-0.35 - 0.9 * math.max(b, 0)), RKnee = V(-0.35 - 0.9 * math.max(-b, 0)), LArm = V(-0.9 * a, 0, -0.15), RArm = V(0.9 * a, 0, 0.15), Elbow = V(1.3) }
end

-- the sheet over the goods, seen from the side: the way each strip of it slides, from the hem over what lies under it (up, back)
local OVER = {
	Ice = { V(0, 0.3, -0.95), V(0, 2.4, -0.8), V(0, 3.3, -0.4), V(0, 3.45, 1.2), V(0, 5.4, 2) },
	Pet = { V(0, 0.3, -3.1), V(0, 3.4, -2.9), V(0, 4.75, -1.7), V(0, 4.8, 0.4), V(0, 5.5, 1.65) },
}
local STRIP, FOLD = 1.25, 1 -- how wide a strip is (film_props' EventSheet has this width), how long a piece of it

function FrostIntro.Play()
	local EventFilm, EventWays = require(script.Parent:FindFirstChild("EventFilm")), require(script.Parent:FindFirstChild("EventWays"))
	local c = EventFilm.Measure(nil, WORD)
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local src = assets and assets:FindFirstChild("Props") and assets.Props:FindFirstChild("HubFrostSleigh")
	local pvc = FlightFilm.Get("PetVisualController")
	if not (c and src and pvc) then
		return nil
	end
	c.Name, c.SkipAfter = "FrostIntro", 0.5
	local k, w = EventWays.With(c)
	local h, calm, track, smooth, out, bump = k.H, k.Calm, w.track, w.smooth, w.out, w.bump
	if (k.near(6.4, -0.9, 4) - k.at(0, 0, 4)).Magnitude < 4.4 * h then -- no room before him for the lens
		k.Set:Destroy()
		return nil
	end
	if not known then
		known = true
		w.poses(POSES)
	end

	------------------------------------------------------------------------------------------------ the place: the stand's own space, its front -Z

	local S = WorldConfig.StationCFrame("FrostStall")
	local function s(x, y, z)
		return S * V(x, y, z)
	end
	local lawn = workspace:Raycast(s(0, 6, -7), U * -9, c.Rays)
	local ground = if lawn then S:PointToObjectSpace(lawn.Position).Y else 0
	local BELOW = V(5.2, 1.8, -7.4) -- the lens for the potion; the sheet flies off over it

	-- what the stand is made of, a copy: { part = { P, At = its place round the stand's point } }
	local sleigh, pivot = {}, src:GetPivot()
	for _, p in src:GetDescendants() do
		if p:IsA("BasePart") then
			local q = p:Clone()
			q.Anchored, q.CanCollide, q.CanQuery, q.CanTouch = true, false, false, false
			q.CFrame, q.Parent = CF(s(0, -60, 0)), k.Set
			sleigh[p.Name] = { P = q, At = pivot:ToObjectSpace(p.CFrame) }
		end
	end
	local function far(t) -- how much of its way is left
		local left = math.max(TOUCH - t, 0)
		return 52 * left + 238 * left * left
	end
	local COMES = V(-20, 0, 217).Unit -- out of the sky over the valley, through the gate
	local function onWay(d)
		return V(COMES.X * d, 0.38 * d + 2.6 * (1 - math.exp(-d / 4)), 13 + COMES.Z * d) -- over the rim of the hub
	end
	local function sled(t)
		local p, nose = onWay(far(t)), track(t, { { TOUCH - 0.4, 20 }, { TOUCH - 0.07, -13 }, { TOUCH + 0.04, 0 } })
		if t >= TOUCH then
			local u = 1 - math.min((t - TOUCH) / (STOP - TOUCH), 1)
			p = V(0, 0.7 * bump(t, TOUCH + 0.03, TOUCH + 0.24) + 0.22 * bump(t, WORD, WORD + 0.16), 13 * u * u)
		end
		local yaw = track(t, { { TOUCH - 0.22, -90 }, { TOUCH + 0.32, 9 }, { TOUCH + 0.56, 0 } }) -- it flies bow first and skids broadside
		local lean = track(t, { { TOUCH + 0.08, 0 }, { STOP - 0.08, 15 }, { STOP + 0.15, -5 }, { STOP + 0.33, 1.5 }, { STOP + 0.5, 0 } })
		for _, at in TUGS do
			lean -= 2.2 * bump(t, at, at + 0.3)
		end
		local edge = V(0, 0, if lean > 0 then -1.5 else 6) -- it tips over the edge it leans to
		return S * CF(p.X, p.Y, p.Z + 2.25) * ANG(0, rad(yaw), rad(nose)) * CF(0, 0, -2.25) * CF(edge) * ANG(rad(-lean), 0, 0) * CF(-edge)
	end
	-- its wings and the merchant's arm turn round these points (as in Flight/HubAmbience)
	local HINGES = { HubFrostSleighWingL = { V(2.75, 3.3, 1.85), -Vector3.xAxis }, HubFrostSleighWingR = { V(2.75, 3.3, 4.95), Vector3.xAxis }, HubFrostSleighArm = { V(-3.64, 6.25, 3.12), Vector3.zAxis } }
	local function turned(name, t)
		if name == "HubFrostSleighArm" then
			local a = 14 * math.sin(9 * t) * smooth((t - CHOO) / 0.3) -- at the end he waves
			for _, at in TUGS do
				a += track(t, { { at - 0.2, 0 }, { at - 0.03, -22 }, { at + 0.12, 40 }, { at + 0.42, 0 } })
			end
			return a
		end
		return if t < TOUCH then 24 + 20 * math.sin(26 * t) else track(t, { { TOUCH, 30 }, { STOP, 46 }, { STOP + 0.5, 2 }, { WORD, 2 }, { WORD + 0.3, 26 } }) + 3 * math.sin(3 * t)
	end
	local MITTEN = V(-4.25, 7.6, 3)
	local function mitten(t)
		local g = HINGES.HubFrostSleighArm
		return CF(g[1]) * CFrame.fromAxisAngle(g[2], rad(turned("HubFrostSleighArm", t))) * (MITTEN - g[1])
	end

	------------------------------------------------------------------------------------------------ the sheet: strips of cloth in folds, each strip slides along its way

	local strips = {}
	local function bit(size, color)
		local p = k.part(size / h, color, CF(s(0, -60, 0)))
		p.CastShadow = true
		return p
	end
	local function strip(i)
		local x = -4.35 + STRIP * (i - 1)
		local tall = i > 3 -- over the potion, too
		local q = { X = x, I = i, Tall = tall, Tug = if i < 3 then 2 else 1, Off = if i < 3 then 5.2 else 8.4, Way = {}, Bits = {}, Flakes = {}, Fixed = 0 }
		for _, p in OVER[if i < 3 then "Ice" else "Pet"] do
			table.insert(q.Way, V(x, p.Y, p.Z))
		end
		if tall then
			table.insert(q.Way, V(x, 9.9, 1.95))
			table.insert(q.Way, V(x, 10.35, 3.3))
		elseif i == 3 then
			table.insert(q.Way, V(-3.2, 6.7, 1.75)) -- past the merchant's chest
		end
		q.Fixed = #q.Way
		local function sewn(name, long) -- { P, Off }
			local e = k.prop(name)[1]
			if e then
				e.P.Size, e.P.CastShadow, e.P.CFrame, e.Off = V(e.Size.X, e.Size.Y, e.Size.Z * long), true, CF(s(0, -60, 0)), CF(e.At.Position)
			end
			return e
		end
		for n = 1, if tall then 17 elseif i == 3 then 12 else 9 do
			table.insert(q.Bits, sewn("EventSheet", FOLD + 0.18))
			if (n + 2 * i) % 4 == 1 then -- a snowflake sewn on, in rows that are set off from strip to strip
				q.Flakes[n] = sewn("EventFlake", 1)
			end
		end
		q.Hem = sewn("EventHem", 1)
		if q.Hem then
			table.insert(strips, q)
		end
	end
	local function place(q, d) -- the place d studs along a strip's way, nil behind its end
		for i = 2, #q.Way do
			local p, r = q.Way[i - 1], q.Way[i]
			local m = (r - p).Magnitude
			if d <= m then
				return p:Lerp(r, d / m)
			end
			d -= m
		end
		return nil
	end
	local function sheet(t, base)
		local hand, off = mitten(math.min(t, TUGS[3])), t - TUGS[3]
		local swing = 1.7 * bump(t, STOP - 0.3, STOP + 0.12) - 0.9 * bump(t, STOP + 0.1, STOP + 0.45) + (if t < TOUCH then 0.4 * math.sin(30 * t) else 0)
		for _, q in strips do
			-- the end of its way: his mitten and down from it, or over the potion and down behind the sleigh
			for i, p in if q.Tall then { V(q.X, 9.2, 4.9), V(q.X, 6, 6.6), V(q.X, 0, 6.8) } else { hand, hand + V(-0.3, -2.6, -0.5), hand + V(-0.3, -5.4, -0.35) } do
				q.Way[q.Fixed + i] = p
			end
			local x = math.min(t, TUGS[3]) - TUGS[q.Tug] - 0.022 * (q.I - 1)
			local d = q.Off * out(x / 0.34) - 0.3 * bump(x, -0.14, 0)
			local ripple = 0.05 + 0.24 * bump(x, -0.05, 0.6) + (if t < TOUCH then 0.12 else 0) -- waves run up it as it is pulled
			for n = 0, #q.Bits do -- 0 = the hem
				local e = if n == 0 then q.Hem else q.Bits[n]
				local p, flake = e.P, q.Flakes[n]
				local a, b = place(q, d + (if n == 0 then -0.1 else (n - 1) * FOLD)), place(q, d + (if n == 0 then 0.3 else n * FOLD))
				local u = if off > 0 then off / 0.36 - 0.05 * math.abs(q.I - 5) - 0.012 * n else 0
				local clear = if a and b and u < 1 then 0 else 1
				if clear == 0 then
					local la, lb = math.clamp(1 - a.Y / 3.4, 0, 1) ^ 1.5, math.clamp(1 - b.Y / 3.4, 0, 1) ^ 1.5 -- what hangs free swings
					local up = d + n * FOLD
					a, b = a - V(0, 0, swing * la) + V(0, 0.7, -0.7) * (ripple * math.sin(1.9 * (up - FOLD) - 15 * t + 0.8 * q.I)), b - V(0, 0, swing * lb) + V(0, 0.7, -0.7) * (ripple * math.sin(1.9 * up - 15 * t + 0.8 * q.I))
					local cf = CFrame.lookAt((a + b) / 2, (a + b) / 2 + (b - a), Vector3.xAxis) * CF(if n == 0 then 0.03 else 0, 0, 0)
					if u > 0 then -- the third pull whips it all away, over the lens
						local to = BELOW + V(1.1 * (q.I - 3.5) + 2, 0.5 + 0.35 * n, -5)
						cf = CF(cf.Position:Lerp(to, u ^ 1.7) + U * (4 * math.sin(math.pi * u))) * cf.Rotation * ANG(0, -1.9 * u + 0.5 * u * math.sin(1.3 * n - 18 * off), 0)
					end
					k.move(p, base * cf * e.Off)
					if flake then
						k.move(flake.P, base * cf * CF(0.1, 0, 0))
					end
				end
				if p.Transparency ~= clear then
					p.Transparency = clear
					if flake then
						flake.P.Transparency = clear
					end
				end
			end
		end
	end

	------------------------------------------------------------------------------------------------ snow: the wave from under the runners, then the white ground it leaves

	local COLS, THROW = if k.Few then 4 else 7, TOUCH + 0.12
	local BELLY, CREST = RGB(150, 176, 226), RGB(214, 226, 248)
	local heaps, chunks, laid, rnd = {}, {}, false, Random.new(11)
	local function heap(n)
		local row, u = (n - 1) // COLS, ((n - 1) % COLS + 0.5) / COLS - 0.5 -- row 0 = the crest
		local p = FlightFilm.Cloud(string.format("T%02d", 5 + 5 * n % 17), 0.3, CF(s(0, -60, 0)), CREST:Lerp(BELLY, row / 2)) -- a lump of many cubes, small ones over them all
		if p then
			CloudWall.Skin(p)
			p.Parent, p.Transparency, p.CastShadow = k.Set, 1, true
			table.insert(heaps, { P = p, Size = p.Size, N = n, Row = row, U = u, Late = 0.09 * math.abs(u) + rnd:NextNumber(0, 0.03), Out = ({ 34, 25, 14 })[row + 1], Up = ({ 25, 21, 13 })[row + 1] + rnd:NextNumber(-1.5, 1.5) })
		end
	end
	local function chunk()
		local a = 0.35 + 0.95 * rnd:NextNumber() ^ 2
		local p = FlightFilm.Cloud("Bit", a, CF(s(0, -60, 0)), CREST:Lerp(BELLY, rnd:NextNumber(0, 0.5))) or bit(V(a, a, a), CREST)
		p.Transparency, p.Parent = 1, k.Set
		table.insert(chunks, { P = p, U = rnd:NextNumber(-1, 1), Up = rnd:NextNumber(0.7, 1.25), Out = rnd:NextNumber(0.75, 1.2), Spin = rnd:NextNumber(-6, 6) })
	end
	local field = k.part(V(1, 1, 1), RGB(162, 182, 226), CF(s(0, -60, 0))) -- the lawn under snow: its own studs and squares, in white
	field.Size = V(30, 0.3, 30)
	for _, d in if lawn then lawn.Instance:GetChildren() else {} do
		if d:IsA("Texture") then
			d:Clone().Parent = field
		end
	end
	local function show(p, on)
		if p.Transparency ~= (if on then 0 else 1) then
			p.Transparency = if on then 0 else 1
		end
	end
	local function wave(t)
		local rolls = t < FRONT and not calm
		for _, q in heaps do
			local x = t - THROW - q.Late
			if rolls and x > 0 then
				q.P.Size = q.Size * (0.28 + 0.3 * out(x / 0.3))
				k.move(q.P, S * CF(q.U * (13 + 12 * x), math.max(q.Up * x - 33 * x * x, ground - 1), 6 - q.Out * x) * ANG(-2.4 * x, 0.9 * (q.N % 4), 0))
				show(q.P, true)
			elseif not rolls and not laid then -- once: a white field from the stand to the lens, and the same heaps, low, are its rim on three sides
				field.CFrame = S * CF(0, ground + 0.05, -15.5)
				q.P.Size = V(28 / COLS + 2.4, 0.8 + 0.2 * (q.N % 3), 2.6)
				k.move(q.P, S * (if q.Row == 0 then CF(28 * q.U, ground + 0.1, -0.6) else CF(if q.Row == 1 then -15 else 15, ground + 0.1, -15.5 + 29 * q.U) * ANG(0, math.pi / 2, 0)))
				q.P.Color = RGB(190, 206, 240) -- (whiter it burns out)
				q.P:ClearAllChildren() -- pressed flat, its small cubes look like paving
				show(q.P, true)
			end
		end
		laid = laid or not rolls
		for _, q in chunks do -- lumps of it: with the wave, and once more with the sneeze
			local again = t >= CHOO
			local x = t - (if again then CHOO else THROW)
			local on = not calm and x > 0 and x < (if again then 0.9 else FRONT - THROW)
			if on then
				local at = if again then V(3.6 * q.U * (0.3 + 2 * x), 2.6 + 9 * q.Up * x - 20 * x * x, -3 - 22 * q.Out * x) else V(q.U * (7 + 7 * x), 27 * q.Up * x - 33 * x * x, 5.5 - 31 * q.Out * x)
				k.move(q.P, S * CF(at.X, math.max(at.Y, ground + 0.3), at.Z) * ANG(q.Spin * x, q.Spin, q.Spin * x * 0.7))
			end
			show(q.P, on)
		end
	end

	-- the clouds it leaves behind on its way down
	local puffs = {}
	local function puff(i)
		local d = ({ 7, 18, 32, 50, 72, 98, 128, 162 })[i]
		local p = FlightFilm.Cloud(if i % 2 == 0 then "Wad1" else "Wad2", 1, CF(s(0, -60, 0)), RGB(206, 220, 244))
		if p then
			p.Parent, p.Transparency = k.Set, 1
			table.insert(puffs, { P = p, Size = p.Size, At = onWay(d) - U * 1.5, D = d, Big = 0.45 + d / 200, Turn = i * 1.7 })
		end
	end
	local function clouds(t)
		local d = far(t)
		for _, q in puffs do
			local since = if d < q.D and t >= STAGE then t - (TOUCH + (52 - math.sqrt(52 * 52 + 952 * q.D)) / 476) else -1
			local big = q.Big * out(since / 0.14) * (1 - smooth((since - 0.2) / 0.55))
			local clear = if since > 0 and big > 0.03 and not calm then 0 else 1
			if clear == 0 then
				q.P.Size = q.Size * big
				k.move(q.P, S * CF(q.At + U * (2 * since)) * ANG(0, q.Turn + since, 0))
			end
			if q.P.Transparency ~= clear then
				q.P.Transparency = clear
			end
		end
	end

	-- one flake, big enough to be a friend; it comes back as the light in the sky
	local flake = nil
	local art = assets:FindFirstChild("FilmSets") and assets.FilmSets:FindFirstChild("FrostFlake")
	local shape = art and art:FindFirstChildWhichIsA("BasePart")
	if shape then
		local p = shape:Clone()
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow, p.Color, p.Transparency = true, false, false, false, false, RGB(140, 200, 255), 1
		p.Parent = k.Set
		flake = { P = p, Size = shape.Size }
	end
	-- it settles on the bend of his right wing (of a long wing: on the arm before it), beside his cheek: of all ways to turn the wing's
	-- inner half, the one that brings that place nearest to there; every pair of wings has its own shape and size
	local seat, off, arm, perch, reached = k.at(1, 1.8, 5.5), V(0, 0.5, -1.2) * h, nil, nil, { 0, 0 } -- off = from the wing's bone to the flake
	for _, j in k.Joints do
		if j.Side > 0 and j.Top then
			if j.Outer then perch = j.C0.Position else arm = j end
		end
	end
	if arm and perch and arm.M.Part0 then
		local bend = arm.M.C1:Inverse() * perch
		local long = math.max(bend.Magnitude / (2.7 * h), 1)
		perch, off = arm.M.C1 * (bend / long), off * long
		local back, best = c.Char.HumanoidRootPart.CFrame:ToObjectSpace(arm.M.Part0.CFrame) * arm.C0, math.huge
		for sweep = -100, 40, 10 do
			for flap = -70, 70, 10 do
				local miss = (back * (ANG(0, rad(-sweep), 0) * ANG(0, 0, rad(flap)) * (bend / long)) - V(1.8, 1.8, -0.4) * h).Magnitude
				if miss < best then
					best, reached = miss, { sweep, flap }
				end
			end
		end
	end
	local function drift(t) -- the flake's place: down onto his wing, and off again into the sky behind him
		if t < CATCH then
			local x = CATCH - t
			return seat + U * (6 * x * h) + k.R * (1.3 * math.sin(4.6 * x) * h) + k.F * (0.9 * math.sin(3 * x) * h)
		elseif t < FLICK then
			return seat - U * (0.2 * h * bump(t, CATCH, CATCH + 0.22))
		end
		return seat:Lerp(k.at(-24, 3, 42), ((t - FLICK) / (STAGE - FLICK)) ^ 1.25)
	end

	------------------------------------------------------------------------------------------------ the mammoth: a pet like any other, under the sheet until the first pull

	local beast, tricked = nil, false
	local BIG = 0.3
	local function guest()
		pcall(pvc.SpawnRevealPets, {}, CF(c.Foot)) -- a clean table: what an earlier reveal has left is cleared
		local ok, m = pcall(pvc.SpawnAerialPet, { SpeciesId = "FrostMammoth", Scale = BIG, MutMod = "None", Rarity = "Divine" }, CF(s(0, -60, 0)), 0, { Walk = true, GroundY = s(0, 0.7, 0).Y })
		beast = ok and m or nil
	end
	local function pet(t, dt, rate)
		if not beast then
			return
		end
		pvc.MoveRevealPet(beast, sled(t) * CF(0, 0.7, -0.5), true)
		-- its own trick, on the real clock: snow over its head, and 2.72 s after the start the sneeze
		if not tricked and (CHOO - t) / rate + (if t < SLOW.At then LATE else 0) <= 2.72 then
			tricked = true
			pcall(pvc.PlayPetTrick, beast)
		end
		pvc.StepReveal(dt)
	end

	------------------------------------------------------------------------------------------------ him

	local function on(x, z, tx, tz, up) -- he stands at x, z of the stage, his face to tx, tz
		local y = ground + c.Tall + (up or 0)
		return CFrame.lookAt(s(x, y, z), s(tx, y, tz))
	end
	local FIELD = 0.2 -- the snow under his feet
	local function hero(n, t)
		if n == 1 or n == 6 then
			return CF(c.P) * (if n == 1 then k.Was:Lerp(c.Home, smooth(t / 0.3)) else c.Home)
		elseif n == 2 then
			return on(2.7, -8.2 - 0.5 * smooth((t - TOUCH + 0.1) / 0.2), -6, -1.5)
		elseif n == 3 then -- beside the bow; back with a hop from the mammoth, and round to the pane
			local go = smooth((t - TUGS[2] + 0.28) / 0.3)
			local at = V(-4.9, 0, -3.6 - 0.7 * smooth((t - TUGS[1] - 0.05) / 0.2)):Lerp(V(-6.3, 0, 0.5), go)
			local to = V(0, 0, -0.6):Lerp(V(-3.7, 0, 0.7), go)
			return on(at.X, at.Z, to.X, to.Z, FIELD + 0.4 * bump(t, TUGS[1] + 0.05, TUGS[1] + 0.28))
		elseif n == 4 then
			local back = smooth((t - TUGS[3] - 0.12) / 0.4)
			return on(-6.1 - 0.7 * back, -0.8 - 0.5 * back, 0.3, 2.6, FIELD)
		end
		if t < CHOO then -- away from it, but not fast enough
			return on(-2.6, -4 - 8 * math.max(t - WIDE - 0.08, 0), -1.4, -26, FIELD)
		end
		local x = t - CHOO
		local go = 1 - (1 - math.min(x / 0.95, 1)) ^ 3
		local y = 0.62 * h + (c.Tall - 0.62 * h) * (1 - smooth(x / 0.16)) + 1.6 * bump(t, CHOO, CHOO + 0.32)
		local p = s(-2.5 - 0.7 * smooth(go), ground + FIELD + y, -6.7 - 9 * go)
		return CFrame.lookAt(p, p + (s(1.2, 0, -25) - s(-3.2, 0, -15.7))) * ANG(0, rad(26 * (1 - go)), 0) * ANG(rad(-90) * smooth(x / 0.2), 0, 0)
	end

	local gaze = c.Watch
	local function body(n, t, dt, rig, f)
		local eye = f.view.Position
		local function moves(list)
			w.act(rig, t, list)
		end
		if n == 1 then
			moves({ { 0, "stand", 0.3 }, { 0.3, "wayCatch", 0.24 }, { CATCH + 0.05, "wayClose", 0.18 }, { HEARS, "wayHear", 0.12 }, { FLICK - 0.05, "wayToss", 0.1 } })
			gaze(rig, if t < HEARS or t > FLICK then drift(t) else eye + U * 14 - k.F * 4, dt * 16, 40, 50)
		elseif n == 2 then
			moves(if calm then { { 0, "wayStare", 0.1 } } else { { STAGE, "wayStare", 0.01 }, { TOUCH - 0.12, "wayWhoa", 0.12 }, { TOUCH + 0.22, "wayDuck", 0.14 } })
			if t < TOUCH + 0.2 or calm then
				gaze(rig, sled(t).Position + U * 2, dt * 16, 40, 50)
			end
		elseif n == 3 then
			moves({ { FRONT, "stand", 0.01 }, { TUGS[1] + 0.03, "wayHop", 0.1 }, { TUGS[1] + 0.28, "stand", 0.1 }, { TUGS[2] + 0.04, "wayPane", 0.12 } })
			for _, at in { TUGS[2] + 0.2, TUGS[2] + 0.31 } do
				BodyPose.Apply(rig, BodyPose.Get("wayKnock", rig), bump(t, at - 0.05, at + 0.05))
			end
			gaze(rig, if t < TUGS[1] + 0.3 then s(0, 3.2, -1.6) else s(-3.7, 1.9, 0.6), dt * 18, 44, 40)
		elseif n == 4 then
			moves({ { ASIDE, "stand", 0.01 }, { TUGS[3] + 0.12, "wayAwe", 0.24 } })
			gaze(rig, s(0.4, 7.4, 2.6), dt * 14, 30, 60)
		elseif n == 5 then
			if t < CHOO then
				moves({ { WIDE, "wayAwe", 0.01 }, { WIDE + 0.05, "stand", 0.08 } })
				BodyPose.Apply(rig, running(t), smooth((t - WIDE - 0.05) / 0.1))
				gaze(rig, eye, dt * 14, 40, 40)
			else
				moves({ { CHOO, "wayHop", 0.01 }, { CHOO + 0.05, "wayBelly", 0.14 }, { CHOO + 0.75, "wayProp", 0.2 } })
				local kick = smooth((t - CHOO - 0.8) / 0.2)
				local a, b = 30 * math.sin(15 * t), 30 * math.sin(15 * t + math.pi)
				BodyPose.Apply(rig, BodyPose.Get("wayProp", rig), if kick > 0 and not calm then kick else 0, { LKnee = V(rad(a), 0, 0), RKnee = V(rad(b), 0, 0) })
				gaze(rig, if t > WORD + 0.35 and t < WORD + 0.75 then s(4, 14, -14) else eye, dt * 12, 20, 82, V(rad(4 * math.sin(40 * t)) * kick, 0, 0))
			end
		else
			local shake = if calm then 0 else math.sin(46 * (t - HOME)) * (1 - smooth((t - HOME) / 0.4)) -- the snow off his wings
			w.act(rig, t, { { HOME, "stand", 0.01 } }, { Waist = V(0, 0.22 * shake, 0) })
			gaze(rig, eye, dt * 13, 44, 40, V(0, 0.3 * shake, 0))
		end
		if n ~= 5 or t < CHOO then
			BodyPose.Ground(rig)
		end
	end

	-- his wings by hand, in degrees { pitch, sweep, flap }: folded; the right one's bend at his cheek, then flicked up; flat on the snow
	local function wings(n, t)
		local reach = if n == 1 then smooth((t - 0.3) / 0.28) else 0
		local toss = if n == 1 then out((t - FLICK) / 0.09) * (1 - 0.6 * smooth((t - FLICK - 0.1) / 0.2)) else 0
		local dip = if n == 1 then bump(t, CATCH, CATCH + 0.22) else 0 -- the flake weighs next to nothing, but he feels it
		local flat = if n == 5 then smooth((t - CHOO - 0.05) / 0.2) else 0
		local open = if n == 2 then 0.3 * (1 - smooth((t - TOUCH) / 0.2)) elseif n == 3 then 0.6 * bump(t, TUGS[1] + 0.02, TUGS[1] + 0.4) elseif n == 4 then 0.4 * smooth((t - TUGS[3] - 0.1) / 0.3)
			elseif n == 5 then 0.3 else 0
		local beat = 9 * math.sin(if n == 5 then 13 * t else 5 * t) * math.max(open, 0.15)
		k.wings(if n == 6 then 1 - smooth((t - HOME) / 0.4) else smooth(t / 0.3), function(j)
			local a = if j.Outer then { 0, 20 - 24 * open, -10 + 18 * open + beat } else { 0, 72 - 66 * open, (if j.Top then 0 else -20) + 16 * open + beat }
			local b, by = nil, flat
			if j.Side > 0 and j.Top and reach > 0 then
				b, by = if j.Outer then { 0, 46, -16 } else { 0, reached[1], reached[2] - 6 * dip + 46 * toss }, reach
			elseif flat > 0 then
				b = if j.Outer then { 0, 0, -38 + beat } else { 0, -8, (if j.Top then -64 else -30) + beat }
			end
			for i = 1, if b then 3 else 0 do
				a[i] += (b[i] - a[i]) * by
			end
			return a
		end)
	end

	------------------------------------------------------------------------------------------------ light, flakes in the air, bursts, sounds

	local gold = k.light(AMBER)
	local T = FXKit.T
	local function snowfall(cf, size, rate)
		if not T.snow then
			return
		end
		local e = FXKit.emitter(k.part(size / h, WHITE, cf, 1), { tex = T.snow, life = NumberRange.new(4, 6), size = FXKit.seq({ 0.5, 0.62, 0.5 }, 0.3), alpha = FXKit.fade(0, 0.12, 0.25), color = FXKit.cs(WHITE), speed = NumberRange.new(0, 1.5),
			accel = V(0.5, -2.4, 0.3), drag = 0.5, spin = NumberRange.new(-50, 50), light = 0.3, influence = 0.3, shape = Enum.ParticleEmitterShape.Box, name = "Flakes" })
		e.Rate = rate * FXKit.DeviceScale * (if calm then 0.5 else 1)
		e.Enabled = true
		e:Emit(math.floor(e.Rate * 3)) -- the air is full of them at once
	end
	FlightFilm.Fx("IntroPuff", FXKit.layers(
		FlightFilm.Drum(T.smoke or T.dust, 9, NumberRange.new(8, 20), { 1.4, 3.2, 4.4 }, NumberRange.new(0.45, 0.85), FXKit.cs(RGB(226, 236, 252)), { book = if T.smoke then "once" else nil, light = 0.1, influence = 1, alpha = FXKit.fade(0.25, 0.05, 0.4) }),
		if T.snow then { n = 18, spec = { tex = T.snow, life = NumberRange.new(0.6, 1.3), size = FXKit.seq({ 0.4, 0.55, 0.25 }, 0.3), alpha = FXKit.fade(0, 0.05, 0.6), color = FXKit.cs(WHITE), speed = NumberRange.new(9, 24), drag = 1.4,
			spread = Vector2.new(180, 180), accel = V(0, -13, 0), light = 0.3, spin = NumberRange.new(-200, 200) } } else nil))
	if T.star4 then
		FlightFilm.Fx("IntroTwinkle", FXKit.layers({ n = 14, spec = { tex = T.star4, life = NumberRange.new(0.5, 1), size = FXKit.seq({ 0.2, 0.7, 0 }, 0.3), alpha = FXKit.fade(0, 0.05, 0.5), color = FXKit.cs(RGB(255, 240, 200), RGB(255, 206, 110)), speed = NumberRange.new(5, 13), drag = 3,
			spread = Vector2.new(180, 180), light = 0.8 } }))
	end
	local function burst(t, name, where, scale)
		k.go(t, function()
			if not calm then
				FlightFilm.Emit(name, CF(where()), nil, scale)
			end
		end)
	end
	local slow = if calm then 0 else LATE
	k.sound(0.02, "CueGift", { Land = WORD + slow, FadeIn = 0.5 })
	k.go(0.04, function() FlightFilm.Light(COLD, 1.1) end)
	k.sound(0.05, "StormGust", { Volume = 0.3, Pitch = 1.1, FadeIn = 0.3 })
	k.sound(0.36, "FeatherFlutter", { Volume = 0.5 })
	k.sound(CATCH, "CrystalPing", { Volume = 0.6 })
	for i, at in { HEARS - 0.06, HEARS + 0.06, 1.14, 1.24, 1.42, 1.54, 1.68, 1.8, 1.94, 2.06 } do -- the bells of the sleigh, nearer and nearer
		k.sound(at, "CrystalPing", { Volume = 0.14 + 0.05 * i, Pitch = if i % 2 == 1 then 1.5 else 1.68 })
	end
	k.sound(FLICK, "FingerFlick", { Volume = 0.8 })
	k.sound(FLICK + 0.03, "WhooshFast", { Volume = 0.45, Pitch = 1.25 })
	k.sound(STAGE - 0.1, "SwellRush", { Land = TOUCH - STAGE + 0.1 })
	k.sound(STAGE + 0.2, "WhooshBig", { Land = TOUCH - STAGE - 0.2 })
	k.cue(TOUCH, { Sfx = "HitSub", Shake = { 1.1, 0.5 } })
	k.sound(TOUCH, "BodyThud")
	k.sound(TOUCH, "WoodCreak", { Volume = 0.6, Pitch = 0.8 })
	k.go(TOUCH, function() FlightFilm.Light(SNOWY, 0.25) end)
	k.sound(TOUCH + 0.04, "IceSkate", { For = STOP - TOUCH + slow, FadeOut = 0.12, Volume = 0.7 })
	k.sound(THROW, "SnowBurst", { Pitch = 0.75 })
	k.sound(THROW + 0.1, "StormGust", { Volume = 0.6 })
	k.sound(STOP - 0.04, "HeelSkid", { Pitch = 0.75, Volume = 0.6 })
	k.cue(FRONT - 0.08, { Sfx = "SnowBurst", Shake = { 0.7, 0.3 } })
	k.sound(FRONT - 0.04, "PillowPat", { Pitch = 0.7 })
	burst(TOUCH, "IntroPuff", function() return s(-3, 1, 9) end, 1.5)
	burst(TOUCH + 0.05, "IntroPuff", function() return s(3, 1, 9) end, 1.5)
	burst(STOP - 0.1, "IntroPuff", function() return s(0, 1, -2) end, 1.2)
	for i, at in TUGS do
		k.sound(at, "ClothRush", { Pitch = 1.3 + 0.12 * i, Volume = 0.6 + 0.1 * i })
		k.sound(at + 0.02, "WoodCreak", { Volume = 0.4, Pitch = 0.9 + 0.1 * i })
	end
	k.sound(CHOO - 2.2, "TrumpetCall", { Volume = 0.45, Pitch = 1.4, For = 0.7, FadeOut = 0.3 }) -- its trunk goes up
	k.sound(CHOO - 1.67, "Pfff", { Volume = 1.6 }) -- and showers it with snow
	k.sound(TUGS[2] + 0.06, "CrystalRing", { Volume = 0.5 })
	k.sound(TUGS[2] + 0.2, "GlassTap")
	k.sound(TUGS[2] + 0.31, "GlassTap", { Pitch = 1.12 })
	k.sound(TUGS[3] + 0.04, "WhooshBy", { Land = 0.22 })
	k.cue(TUGS[3] + 0.2, { Sfx = "HitMagic", Opts = { Volume = 0.7 }, Shake = { 0.35, 0.25 } })
	k.sound(TUGS[3] + 0.2, "GlideShimmer", { Volume = 0.6 })
	burst(TUGS[1] + 0.03, "IntroPuff", function() return s(0.4, 0.8, -3) end, 0.4) -- low: nothing hides what comes to light
	burst(TUGS[2] + 0.1, "IntroTwinkle", function() return s(-3.7, 2.6, -0.8) end, 0.6)
	burst(TUGS[3] + 0.18, "IntroTwinkle", function() return s(0.35, 7.6, 3) end, 1.4)
	k.sound(CHOO - 1.08, "GiantSneeze", { Land = 1.08, Pitch = 1.3 })
	k.cue(CHOO, { Sfx = "SnowBurst", Shake = { 0.6, 0.3 } })
	k.sound(CHOO + 0.02, "WhooshFast", { Volume = 0.8 })
	k.sound(CHOO + 0.2, "IceSkate", { Volume = 0.5, Pitch = 1.3, For = 0.7, FadeOut = 0.3 })
	burst(CHOO, "IntroPuff", function() return s(0, 2.6, -3.4) end, 1)
	burst(CHOO + 0.2, "IntroPuff", function() return hero(5, FlightFilm.Now().T).Position end, 0.7)
	k.cue(WORD, { Sfx = "BoxSlam", Opts = { Pitch = 0.85 }, Shake = { 0.8, 0.4 } })
	k.sound(WORD, "HitBoom", { Volume = 0.5 })
	burst(WORD + 0.03, "IntroPuff", function() return s(-2, 9.6, 2) end, 1.2) -- the snow comes off the sleigh
	k.sound(DAYS, "CrystalPing", { Pitch = 1.3, Volume = 0.7 })
	k.sound(CHOO + 0.85, "BoyGiggle")
	k.sound(HOME - 0.25, "WhooshBy", { Land = 0.2 })
	k.sound(HOME - 0.15, "StormGust", { Volume = 0.45 })
	burst(HOME - 0.16, "IntroPuff", function() return s(1.6, 2, -22.6) end, 1.3) -- the gust that takes the words along
	burst(HOME + 0.04, "IntroPuff", function() return c.P + U * h end, 0.45) -- and what is left of it on him
	k.mode(0.3, "idle")
	k.mode(HOME + 0.3, nil)
	k.go(HOME, function() FlightFilm.Day(0, L - HOME) end)

	------------------------------------------------------------------------------------------------ the words

	local gui, name, left = nil, nil, nil
	local frost = EventsConfig.FrostState(workspace:GetServerTimeNow())
	local function words()
		gui = UITheme.screenGui(Players.LocalPlayer:FindFirstChildOfClass("PlayerGui"), "FrostIntro", 60)
		name = UITheme.label(gui, { Name = "Name", Text = "FROSTFALL", Caps = true, Size = UDim2.fromScale(0.62, 0.21), Position = UDim2.fromScale(0.5, -0.3), ZIndex = 5, Stroke = 0.14, Glint = true })
		name:SetAttribute("SculptPaint", "sky")
		if frost.Live then
			local days = math.max(1, math.ceil((frost.SeasonEnds - workspace:GetServerTimeNow()) / 86400))
			left = UITheme.label(gui, { Name = "Days", Text = days .. (if days == 1 then " DAY LEFT" else " DAYS LEFT"), Caps = true, Size = UDim2.fromScale(0.4, 0.09), Position = UDim2.fromScale(1.4, 0.375), ZIndex = 5, Stroke = 0.12, Glow = true })
			left:SetAttribute("SculptPaint", "gold")
		end
	end
	local function letters(t)
		if not gui then
			return
		end
		local off = 1.2 * smooth((t - HOME + 0.2) / 0.2) ^ 1.6 -- the gust before the cut takes both along
		local x = t - WORD
		name.Position = UDim2.fromScale(0.5 - off, if x < 0 then 0.21 - 0.55 * math.min(-x / 0.16, 1) ^ 0.7 else 0.21 + 0.02 * math.exp(-10 * x) * math.sin(38 * x))
		if left then
			x = t - DAYS
			left.Position = UDim2.fromScale(0.5 + 0.9 * (1 - out(x / 0.26)) - 0.02 * bump(x, 0.2, 0.36) - 1.2 * smooth((t - HOME + 0.17) / 0.17) ^ 1.6, 0.345)
		end
	end

	------------------------------------------------------------------------------------------------ out of the way: the real stand; the gift beside it, on the stage only; whoever else is near, and their pets

	local real, gift, away = { Parts = {}, Fx = {} }, { Parts = {}, Fx = {} }, { Parts = {}, Fx = {} }
	for into, station in { [real] = "FrostStall", [gift] = "DailyChest" } do
		for folder, m in { HubIsland = station, HubAmbience = "Station_" .. station } do
			local at = workspace:FindFirstChild(folder)
			at = at and at:FindFirstChild(m)
			if at then
				FlightFilm.Cover(into, at)
			end
		end
	end
	local function near(p)
		local q = S:PointToObjectSpace(p)
		return (p - c.P).Magnitude < 14 or math.abs(q.X) < 14 and q.Z > -36 and q.Z < 8
	end
	for _, p in Players:GetPlayers() do
		local r = p ~= Players.LocalPlayer and p.Character and p.Character:FindFirstChild("HumanoidRootPart")
		if r and near(r.Position) then
			FlightFilm.Cover(away, p.Character)
		end
	end
	local others = workspace:FindFirstChild("PetVisuals") and workspace.PetVisuals:FindFirstChild("Followers")
	for _, m in if others then others:GetChildren() else {} do
		if m:IsA("Model") and near(m:GetPivot().Position) then
			FlightFilm.Cover(away, m)
		end
	end

	------------------------------------------------------------------------------------------------ the pictures

	local function mix(t, list) -- a place of the stage that moves: { second, x, y, z }
		local out = {}
		for i, q in list do
			out[i] = { q[1], V(q[2], q[3], q[4]) }
		end
		return S * track(t, out)
	end
	local film, now = nil, 0
	local shots = {
		{ At = 0, Cam = { k.near(7, -0.9, 4.2), k.near(5.6, -1.1, 4.3) }, Mm = { 38, 46 }, Hand = 0.2, Blend = 0.4, Look = function() -- his face and the flake beside it; then after the flake
			return k.at(0, 0, 4.7):Lerp(seat, 0.45 * smooth((now - 0.25) / 0.3)):Lerp(drift(now), smooth((now - FLICK) / 0.12))
		end },
		{ At = STAGE, Mm = { 26, 23 }, Hand = 0.35, Roll = { 0, -3 }, Cam = { s(-2.8, 1.7, -18.2), s(-2.2, 1.4, -19) }, Look = function()
			local q = sled(now).Position
			return (q + U * (3 + 0.03 * far(now))):Lerp(s(0.9, 4.2, 0), smooth((now - TOUCH + 0.25) / 0.5))
		end },
		{ At = FRONT, Mm = { 27, 31 }, Hand = 0.3, Cam = function()
			return mix(now, { { FRONT, 1.4, 3.2, -16 }, { TUGS[1] + 0.28, 0.2, 2.9, -14 }, { TUGS[2] + 0.25, -2.7, 2.6, -9.6 }, { ASIDE, -2.8, 2.5, -9.2 } })
		end, Look = function()
			return mix(now, { { FRONT, -0.6, 3.6, 0 }, { TUGS[1] + 0.28, -1.3, 3.4, 0 }, { TUGS[2] + 0.25, -3.2, 2.9, 0 } })
		end },
		{ At = ASIDE, Mm = { 23, 26 }, Hand = 0.25, Cam = { S * BELOW, S * (BELOW + V(-0.5, 0.2, 0.5)) }, Look = { s(-0.6, 5.2, 0.6), s(-0.4, 5.7, 0.8) } },
		{ At = WIDE, Mm = { 25, 27 }, Hand = 0.3, Roll = { -2, 1 }, Cam = { s(1.5, 1.7, -26), s(1.2, 1.3, -25) }, Look = { s(-4.2, 6, 0), s(-4.4, 6.1, 0) } },
		{ At = HOME, Cam = { c.Low, c.View.Position }, Look = k.homeLook(HOME, L), Mm = { 26, c.Lens }, Ease = "InOut" },
	}

	-- built one thing a frame, all before the first cut
	local jobs = { guest, words, function()
		snowfall(CF(c.P + U * 9), V(46, 24, 46), 34)
	end, function()
		snowfall(S * CF(0, 11, -8), V(60, 26, 64), 44)
	end }
	for i = 1, 6 do
		table.insert(jobs, function() strip(i) end)
	end
	for i = 1, 3 * COLS do
		table.insert(jobs, function() heap(i) end)
	end
	for _ = 1, if k.Few then 14 else 44 do
		table.insert(jobs, chunk)
	end
	for i = 1, 8 do
		table.insert(jobs, function() puff(i) end)
	end

	local function strike() -- the stage is gone with the cut back to him
		k.Set.Parent = nil
		if beast then
			pcall(pvc.RemoveRevealPet, beast)
			beast = nil
		end
	end
	film = k.play(L, shots, { SLOW }, function(t, dt, f)
		local n = f:Shot()
		t = if calm then STILL[n] else t
		now = t
		local job = table.remove(jobs, 1)
		if job then
			job()
		end
		FlightFilm.Hide(real, n < 6)
		FlightFilm.Hide(gift, n > 1 and n < 6)
		FlightFilm.Hide(away, n < 6)
		c.Put(hero(n, t))
		wings(n, t)
		if n == 1 and t < FLICK and arm and perch and arm.M.Part1 then
			seat = arm.M.Part1.CFrame * perch + c.Home * off
		end
		letters(t)
		if n == 6 then
			strike()
			return
		end
		local base = sled(t)
		if n > 1 then
			for part, q in sleigh do
				local g = HINGES[part]
				k.move(q.P, if g then base * CF(g[1]) * CFrame.fromAxisAngle(g[2], rad(turned(part, t))) * CF(-g[1]) * q.At else base * q.At)
			end
			sheet(t, base)
			clouds(t)
			if not calm or n > 2 then
				wave(t)
			end
		end
		pet(t, dt, f.Rate)
		if flake then
			local big = if n == 1 then 0.62 * h + 2.4 * smooth((t - FLICK) / (STAGE - FLICK)) elseif n == 2 then 10 * (1 - smooth((t - STAGE - 0.05) / 0.42)) else 0
			flake.P.Transparency = if big > 0.05 then 0 else 1
			if big > 0.05 then
				flake.P.Size = flake.Size * big
				local at = if n == 1 then CF(drift(t)) * c.Home else S * CF(onWay(far(t)) + V(0, 3, 0))
				k.move(flake.P, at * ANG(0.4 * math.sin(3 * t), 0.5 * math.cos(2.4 * t), (if t < FLICK then 1.6 else 14) * t))
			end
		end
		gold(s(0.35, 7.2, 1.6), 15, 0.9 * smooth((t - TUGS[3] - 0.14) / 0.12)) -- a glow on what stands round the potion: more, and the ice behind it is only white
		k.Dark = n > 2 and n < 6 -- the lens' own lamp would burn out his hair and his hands before the snow
	end, function(t, dt, rig, f)
		local n = f:Shot()
		body(n, if calm then STILL[n] else t, dt, rig, f)
	end, function()
		strike()
		for _, q in { real, gift, away } do
			FlightFilm.Hide(q, false)
		end
		ProximityPromptService.Enabled = true
		if gui then
			gui:Destroy()
		end
	end)
	if film then
		ProximityPromptService.Enabled = false
		FlightFilm.Hide(real, true)
	end
	return film
end

------------------------------------------------------------------------------------------------ its moment

function FrostIntro.Start(State, playing)
	local lp = Players.LocalPlayer
	task.spawn(function()
		while lp:GetAttribute("DataLoaded") ~= true do
			task.wait(1)
		end
		local since, new = os.clock(), (tonumber(lp:GetAttribute("BestZone")) or 0) < 1
		local shown, ready = nil, 0
		while true do
			task.wait(1)
			local frost = EventsConfig.FrostState(workspace:GetServerTimeNow())
			local event = State.WorldEvent and State.WorldEvent.activeEvent
			local stand = workspace:FindFirstChild("HubIsland") and workspace.HubIsland:FindFirstChild("FrostStall")
			if frost.Live and shown ~= frost.SeasonEnds and not EventsConfig.FrostHad({ Once = "Season" }, State.Profile.FrostSeen, frost)
				and (tonumber(lp:GetAttribute("BestZone")) or 0) > 0 and not (new and os.clock() - since < 60) -- never in a newcomer's first minute
				and stand and (event == nil or event == "Frost") and not playing()
				and not (RunService:IsStudio() and workspace:GetAttribute("FrostShift") ~= nil) -- the tools' own Plays (tools/studio.py) ask for it by name
				and require(script.Parent:FindFirstChild("EventFilm")).Measure(nil, 0) then
				ready += 1
			else
				ready = 0
			end
			if ready == 1 then
				local assets = ReplicatedStorage:FindFirstChild("Assets")
				task.spawn(FXKit.load, { assets and assets:FindFirstChild("Pets") and assets.Pets:FindFirstChild("FrostMammoth") or nil, assets and assets:FindFirstChild("FilmSets") and assets.FilmSets:FindFirstChild("FrostFlake") or nil })
			elseif ready > 3 then
				ready = 0
				local ok, film = pcall(FrostIntro.Play)
				if not ok then
					warn("[FrostIntro] " .. tostring(film))
					return -- broken: not again in this session
				elseif film then
					shown = frost.SeasonEnds
					FlightFilm.Get("HUDController").HubAction("FrostSeen", nil) -- at its start: a skipped one was seen, too
				end
			end
		end
	end)
end

return FrostIntro
