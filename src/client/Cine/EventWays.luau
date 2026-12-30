--!nocheck
-- Cine/EventWays (2026-12-24, docs/FILM_VARIETY.md section 10): the second film of each Major Sky Event, so that a player who sees the
-- same event twice in a session does not see the same film twice. Cine/EventFilm takes turns between today's films (version 1) and
-- these, hands over what it has measured (c, see there) and plays version 1 when a film here finds no room (nil) or fails. They are as
-- long as the first ones (Solar 6.7 s, Storm 6 s, the others about 9); the sky is Flight/EventArrival's, on the film's own clock.
--   Solar, "the last bit of shade": the lawn is hot, he hops from one foot to the other and leaps under a tree. The sun swells and burns
--     its crown away, and the shade shrinks, he with it: arms in, side-on behind the bare trunk, at last on one foot on a coin
--     of shade. It goes out, the trunk falls to ash, and in the last moment he throws his wings over his head like a parasol: the front
--     parts round him like water round a rock. His shadow with its wings stays burnt into the lawn, where the tree's was: he backs away from
--     it, waves at it, it does not wave back.
--   Storm, "Zeus draws": his hair and his feathers stand on end; he looks up, takes one step aside, and the bolt strikes where he
--     stood. He runs, they are always one step behind him, and all that are left strike round him at once. Then it is quiet, the lens
--     goes straight up: the burnt marks are a pair of great wings, he stands in their middle and opens his own to match.
--   Eclipse, "eyes in the dark": the light goes but for one glowing feather between his hands. Two eyes open behind him, then four, then
--     twenty; he makes himself small behind his wings, the feather goes out: only eyes. The ring lights up, and they are pets, big and small,
--     looking up at it. He sits down among them and they watch it together, dark against the ring.
--   Frost: both of its films are in Cine/EventFrost and use this kit, and so does Cine/FrostIntro.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local FlightFilm = require(script.Parent:WaitForChild("FlightFilm"))
local Flight = script.Parent.Parent:WaitForChild("Flight")
local FXKit = require(Flight:WaitForChild("FXKit"))
local BodyPose = require(Flight:WaitForChild("BodyPose"))
local WingRig = require(Flight:WaitForChild("WingRig"))
local Shine = require(Flight:WaitForChild("Shine"))

local EventWays = {}

local V, CF, ANG, RGB, rad = Vector3.new, CFrame.new, CFrame.Angles, Color3.fromRGB, math.rad
local U = Vector3.yAxis
local WHITE, BLACK = Color3.new(1, 1, 1), Color3.new(0, 0, 0)

local function smooth(u)
	u = math.clamp(u, 0, 1)
	return u * u * (3 - 2 * u)
end
local function out(u)
	u = math.clamp(u, 0, 1)
	return 1 - (1 - u) * (1 - u) * (1 - u)
end
local function bump(t, from, to) -- 0, up to 1 half way, 0
	return math.sin(math.pi * math.clamp((t - from) / (to - from), 0, 1))
end
-- the value at second t of { { second, value }, ... }: eased from one to the next, still before the first and after the last
local function track(t, list)
	for i = #list, 1, -1 do
		local a, b = list[i], list[i + 1]
		if t >= a[1] then
			local u = if b then smooth((t - a[1]) / (b[1] - a[1])) else 0
			return if not b then a[2] elseif type(a[2]) == "number" then a[2] + (b[2] - a[2]) * u else a[2]:Lerp(b[2], u)
		end
	end
	return list[1][2]
end

-- new poses in degrees; Left / Right = the same with the sides changed over
local function poses(set)
	for name, p in set do
		local r, l = {}, {}
		for k, v in p do
			local side = string.sub(k, 1, 1)
			if k == "RootDrop" then
				r[k], l[k] = v, v
				continue
			end
			r[k] = v * rad(1)
			l[if side == "L" then "R" .. string.sub(k, 2) elseif k ~= "Root" and side == "R" then "L" .. string.sub(k, 2) else k] = V(v.X, -v.Y, -v.Z) * rad(1)
		end
		BodyPose.POSES["way" .. name], BodyPose.POSES["way" .. name .. "2"] = r, l
	end
end
-- his poses over the film: { second, name, seconds it takes }, one after the other
local function act(rig, t, list, add)
	local from = 1
	for i, q in list do
		if t >= q[1] + q[3] then
			from = i
		end
	end
	for i = from, #list do
		local q = list[i]
		if t < q[1] and i > from then
			break
		end
		BodyPose.Apply(rig, BodyPose.Get(q[2], rig), if i == from then 1 else smooth((t - q[1]) / q[3]), add)
	end
end

-- what all three share: the place measured in him (forward = to the light, to its right, up), parts, lights, cues, his wings by hand
local function kit(c)
	local F, R, foot = c.F, c.F:Cross(U), c.Foot
	local h = math.clamp(c.Tall / 3, 0.7, 1.4)
	local set = Instance.new("Folder")
	set.Name = "EventWays"
	set.Parent = FlightFilm.Room()
	local k = { F = F, R = R, H = h, Set = set, Cues = {}, Was = FlightFilm.Root().CFrame.Rotation, Calm = FXKit.calm(c.State), Few = FXKit.DeviceScale < 1 }

	function k.at(f, r, u)
		return foot + (F * f + R * r + U * u) * h
	end
	function k.open(f, r, u) -- how much of the way from him to a place is free
		local from = k.at(0, 0, 3.2)
		local way = k.at(f, r, u) - from
		local hit = workspace:Raycast(from, way, c.Rays)
		return if hit then math.max(hit.Distance - 0.7, 0.5) / way.Magnitude else 1
	end
	function k.seen(f, r, u) -- a place for the lens, this side of whatever stands in the way
		return c.Over(k.at(0, 0, 3.2):Lerp(k.at(f, r, u), k.open(f, r, u)))
	end
	local N = c.Home.LookVector -- to the player's own camera
	function k.near(d, r, u) -- the same, measured along that way: the first picture moves in from there without passing through him
		local p = N * d + N:Cross(U) * r
		return k.seen(p:Dot(F), p:Dot(R), u)
	end
	function k.lawn(f, r) -- how much higher or lower than under him the ground is there; nil = there is none
		local hit = workspace:Raycast(k.at(f, r, 5), U * -8 * h, c.Rays)
		return hit and hit.Position.Y - foot.Y, hit
	end

	function k.part(size, color, cf, clear, neon)
		local p = Instance.new("Part")
		p.Size, p.Color, p.Transparency, p.Material = size * h, color, clear or 0, if neon then Enum.Material.Neon else Enum.Material.SmoothPlastic
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
		p.CFrame = cf
		p.Parent = set
		return p
	end
	-- a model of Assets.FilmSets in pieces, out of sight: { { P, At = its place from the model's point, Size, Hot = it glows } }; {} while it is not installed
	function k.prop(name)
		local list, assets = {}, ReplicatedStorage:FindFirstChild("Assets")
		local src = assets and assets:FindFirstChild("FilmSets") and assets.FilmSets:FindFirstChild(name)
		for _, d in if src then src:GetDescendants() else {} do
			if d:IsA("BasePart") then
				local p = d:Clone()
				p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow, p.Transparency = true, false, false, false, false, 1
				p.Parent = set
				table.insert(list, { P = p, At = src:GetPivot():ToObjectSpace(d.CFrame), Size = d.Size, Hot = d.Material == Enum.Material.Neon })
			end
		end
		return list
	end
	-- a soft round patch that lies on the ground and fades out to its rim: scorched grass, the light of embers, a spot of sun
	function k.patch(size, color, cf, order)
		local p, d = k.part(size, color, cf, 1), Instance.new("Decal")
		d.Texture, d.Face, d.Color3, d.Transparency, d.ZIndex, d.Parent = FXKit.T.glow or "", Enum.NormalId.Top, color, 1, order or 1, p
		return d
	end
	function k.light(color) -- (place, how far, how bright), or nothing = off
		local p, l = k.part(V(0.2, 0.2, 0.2), color, CF(foot), 1), Instance.new("PointLight")
		l.Color, l.Brightness, l.Shadows, l.Parent = color, 0, false, p
		return function(spot, range, bright)
			l.Brightness = bright or 0
			if spot then
				p.CFrame, l.Range = CF(spot), range * h
			end
		end
	end
	local parts, cfs = {}, {}
	function k.move(p, cf)
		table.insert(parts, p)
		table.insert(cfs, cf)
	end
	function k.flush()
		if #parts > 0 then
			workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged)
			table.clear(parts)
			table.clear(cfs)
		end
	end

	function k.cue(t, q)
		q.At = t
		table.insert(k.Cues, q)
	end
	function k.go(t, fn)
		k.cue(t, { Do = fn })
	end
	function k.sound(t, key, opts)
		k.cue(t, { Sfx = key, Opts = opts })
	end
	function k.mode(t, mode)
		k.go(t, function() c.State.CineWings = mode end)
	end

	local joints = {}
	local pair = c.Char:FindFirstChild("ConstellationWings")
	for _, d in if pair then pair:GetDescendants() else {} do
		local p = d:IsA("Motor6D") and d.Name == "Seg" and d.Part1
		if p then
			table.insert(joints, { M = d, C0 = d.C0, Side = p:GetAttribute("Side") or 1, Outer = p:GetAttribute("Seg") == "Outer", Top = (p:GetAttribute("Layer") or "Top") == "Top" })
		end
	end
	k.Joints = joints
	-- his wings by hand, over the game's own motion: w = how much of it, way(joint) = { pitch, sweep, flap } in degrees
	-- (forward over his head +... see FusionWays: flap + = tip up, sweep + = back). WingMotion writes Transform, this turns C0 so that both make the wanted one.
	function k.wings(w, way)
		if pair and WingRig.Is(pair) then -- a folding pair: the same angles as how far it is shut (WingMotion hands them to the driver)
			local function side(s)
				local a, b = way({ Side = s, Outer = false, Top = true }, 1), way({ Side = s, Outer = true, Top = true }, 2)
				local bend = WingRig.Bend(a[3], a[2], b[3], b[2], true)
				bend[4] = math.min(w, 1)
				return bend
			end
			c.State.WingBend = if w > 0 then { Left = side(-1), Right = side(1) } else nil
			return
		end
		for i, j in joints do
			if w <= 0 then
				j.M.C0 = j.C0
			else
				local a, now = way(j, i), j.M.Transform
				local want = ANG(rad(a[1]), 0, 0) * ANG(0, -j.Side * rad(a[2]), 0) * ANG(0, 0, j.Side * rad(a[3]))
				j.M.C0 = j.C0 * now:Lerp(want, math.min(w, 1)) * now:Inverse()
			end
		end
	end

	-- step(second, seconds since the last frame, film), body(the same, his joints), done()
	function k.play(L, shots, slow, step, body, done)
		local rings = { Parts = {}, Fx = {} } -- the launch pad's rings of light would lie right over a face in the sky
		local hub = workspace:FindFirstChild("HubIsland")
		local pad = hub and hub:FindFirstChild("LaunchPad")
		for _, q in if pad then pad:GetChildren() else {} do
			if q.Name == "BoostRing" then
				FlightFilm.Cover(rings, q)
			end
		end
		local film = FlightFilm.Play({
			Name = c.Name or "SkyEvent",
			Mode = "Default",
			Hold = true,
			NoSigns = true,
			Alone = true,
			Busy = c.Name or "SkyEvent",
			Skip = L - 0.02,
			SkipAfter = c.SkipAfter,
			Film = { Length = L, Shots = shots, Cues = k.Cues, Slow = slow },
			Step = function(f, dt)
				step(f.T, dt * f.Speed, f)
				k.flush()
				if not k.Dark then
					FlightFilm.Lamp()
				end
			end,
			Body = function(f, dt, rig)
				body(f.T, dt * f.Speed, rig, f)
			end,
			Done = function()
				k.wings(0)
				FlightFilm.Hide(rings, false)
				set:Destroy()
				c.Land()
				done()
			end,
		})
		if film then
			FlightFilm.Hide(rings, true)
		else
			set:Destroy()
		end
		return film
	end
	-- the last picture, as in version 1: from low before him into the player's own camera
	function k.homeLook(from, L)
		return function()
			return (c.P - U * h):Lerp(c.View.Position + c.View.LookVector * 12, smooth((FlightFilm.Now().T - from) / (L - from)))
		end
	end
	return k
end

------------------------------------------------------------------------------------------------ Solar: the last bit of shade

poses({
	Hot = { Waist = V(-4, 0, 9), Neck = V(4, 0, -10), LArm = V(34, 0, -92), LElbow = V(62), RArm = V(8, 0, 74), RElbow = V(70), LLeg = V(84, 0, -8), LKnee = V(-104), RLeg = V(-4, 0, 3), RKnee = V(-4) },
	Leap = { Waist = V(6), Neck = V(8), LArm = V(120, 0, -40), LElbow = V(20), RArm = V(130, 0, 36), RElbow = V(20), LLeg = V(56, 0, -6), LKnee = V(-50), RLeg = V(-40, 0, 6), RKnee = V(-46) },
	Cool = { Root = V(5), Waist = V(9, 0, 5), Neck = V(4, 0, -7), LArm = V(-14, 0, -34), LElbow = V(66), RArm = V(152, 0, -28), RElbow = V(62), LLeg = V(-6, 0, -9), RLeg = V(22, 0, 7), RKnee = V(-30) },
	Oh = { Waist = V(-8), Neck = V(-3), LArm = V(30, 0, 14), LElbow = V(86), RArm = V(30, 0, -14), RElbow = V(86), LLeg = V(10, 0, 0), LKnee = V(-16), RLeg = V(-4, 0, 0) },
	Post = { Waist = V(3), Neck = V(8), LArm = V(172, 0, 16), LElbow = V(8), RArm = V(172, 0, -16), RElbow = V(8), LLeg = V(1, 0, 4), RLeg = V(1, 0, -4) },
	Coin = { Waist = V(3, 0, -2), Neck = V(10, 0, 3), LArm = V(174, 0, 18), LElbow = V(6), RArm = V(174, 0, -18), RElbow = V(6), LLeg = V(74, 0, 5), LKnee = V(-128), RLeg = V(1, 0, -5) },
	Bare = { Waist = V(2, 0, 4), Neck = V(6), LArm = V(26, 0, -66), LElbow = V(58), RArm = V(26, 0, 66), RElbow = V(58), LLeg = V(4, 0, -9), RLeg = V(4, 0, 9) },
	Parasol = { Root = V(-6), RootDrop = V(0.3), Waist = V(-22), Neck = V(20), LArm = V(58, 0, 34), LElbow = V(112), RArm = V(58, 0, -34), RElbow = V(112), LLeg = V(74, 0, -10), LKnee = V(-98), RLeg = V(44, 0, 10), RKnee = V(-84) },
	Wave = { Waist = V(-6, 0, 10), Neck = V(-6, 0, -4), LArm = V(-10, 0, -20), LElbow = V(20), RArm = V(164, 0, 16), RElbow = V(16), LLeg = V(2, 0, -5), RLeg = V(-2, 0, 6) },
	Shrug = { Waist = V(5), Neck = V(4, 0, 12), LArm = V(36, 0, -46), LElbow = V(84), RArm = V(36, 0, 46), RElbow = V(84), LLeg = V(0, 0, -6), RLeg = V(0, 0, 6) },
})

local EMBERS, LEAF = RGB(255, 104, 30), { { RGB(34, 88, 40), RGB(42, 100, 44) }, { RGB(50, 122, 48), RGB(64, 138, 52) }, { RGB(84, 160, 62), RGB(104, 178, 72) } } -- its underside, its sides, its top
local SUN, COAL = RGB(255, 196, 104), RGB(255, 142, 46)
-- the tree's crown, as the hub's own block trees are made: whatever blocks lie in one of these { forward, aside, up, how wide, how high }, from the trunk's foot
local CROWN, CELL = { { 0, 0, 8.9, 4.3, 2.5 }, { 0.8, 1.7, 10.5, 2.7, 1.9 }, { -1.2, -1.9, 10.1, 2.5, 1.8 }, { -1.8, 0.4, 7.9, 2.9, 1.5 } }, 1.3
local function leafy(x, y, z)
	for _, q in CROWN do
		if ((x * CELL - q[1]) ^ 2 + (y * CELL - q[2]) ^ 2) / q[4] ^ 2 + (z * CELL - 0.6 - q[3]) ^ 2 / q[5] ^ 2 <= 1 then
			return true
		end
	end
	return false
end

function EventWays.Solar(c)
	local k = kit(c)
	local at, h, K, F = k.at, k.H, c.K, k.F
	local L = K + 3.6
	-- the sun swells and the crown burns, from outside in; the cuts, the front, the way home
	local SWELL, TREE, THIN, GONE = { 1.5, 1.8 }, 0.75, 1.95, K - 0.06
	local BARE, OPEN, FRONT, BURNT, HOME = K + 0.1, K + 0.72, K + 1.3, K + 1.9, K + 2.95

	-- S = the side the tree stands on: where the lawn is even for the shade, the trunk and his shadow, and the lens has the most room
	local S, best = nil, 0
	for _, s in { 1, -1 } do
		local even, room = true, 0
		for _, p in { { 2.4, 3.1 }, { 0, 3.1 }, { -2.5, 3.1 }, { -5, 3.1 }, { -4, -0.5 }, { -4, 6.6 } } do
			local d = k.lawn(p[1], p[2] * s)
			even = even and d ~= nil and math.abs(d) < 0.3
		end
		for _, p in { { 3.2, 13.4, 5.4 }, { 0.6, 10.4, 4.4 }, { -8.6, 1.4, 1.2 }, { -2.2, 12.6, 6.6 } } do
			room += k.open(p[1], p[2] * s, p[3])
		end
		if even and room > math.max(best, 2.6) then
			S, best = s, room
		end
	end
	if not S then
		k.Set:Destroy()
		return nil
	end
	local Q, TRUNK = 3.1, 2.4 -- where the shade is, beside him; how far before it the trunk stands
	local right = k.R * S

	------------------------------------------------------------------------------------------------ the tree and its shade

	local leaves, logs, shade = {}, {}, {}
	local rnd = Random.new(7)
	for z = 5, 10 do
		for x = -4, 4 do
			for y = -4, 4 do
				local inside = leafy(x + 1, y, z) and leafy(x - 1, y, z) and leafy(x, y + 1, z) and leafy(x, y - 1, z) and leafy(x, y, z + 1) and leafy(x, y, z - 1)
				if leafy(x, y, z) and not inside then
					local color = LEAF[if not leafy(x, y, z - 1) then 1 elseif not leafy(x, y, z + 1) then 3 else 2][rnd:NextInteger(1, 2)]
					local far = math.sqrt(x * x + y * y)
					color = color:Lerp(if z > 7 then RGB(196, 226, 104) else RGB(24, 70, 40), rnd:NextNumber(0, 0.3)) -- no two alike, sun on the upper ones
					local spot = CFrame.lookAlong(at(TRUNK + x * CELL, (Q + y * CELL) * S, z * CELL - 0.6), F) * ANG(0, rad(rnd:NextNumber(-7, 7)), rad(rnd:NextNumber(-7, 7)))
					local p = FlightFilm.Cloud("Bit", 1, spot, color) or k.part(V(1, 1, 1), color, spot)
					p.Parent = k.Set
					table.insert(leaves, { P = p, Color = color, Size = CELL * rnd:NextNumber(1.02, 1.22),
						From = if far > 1.9 or z > 8 then SWELL[1] + 0.03 * (4 - x) + rnd:NextNumber(0, 0.14) else SWELL[2] + rnd:NextNumber(0, 0.2) }) -- from the sun's side on; its heart goes last
				end
			end
		end
	end
	for i = 1, 7 do
		local turn = CFrame.lookAlong(at(TRUNK, Q * S, 1.02 * i - 0.5), F) * ANG(0, rad(5 * (i % 2)), 0)
		local q = { Bits = k.prop("EventLog"), At = turn, I = i }
		for _, b in q.Bits do
			b.Off, b.P.Size = CF(b.At.Position * h) * b.At.Rotation, b.Size * (V(1.12 - 0.04 * i, 1, 1.12 - 0.04 * i) * h)
			b.P.CFrame = turn * b.Off
		end
		table.insert(logs, q)
	end
	local roots = k.prop("EventRoots")
	for _, b in roots do
		b.P.Size, b.P.CFrame = b.Size * (0.92 * h), CFrame.lookAlong(at(TRUNK, Q * S, 0), F) * CF(b.At.Position * (0.92 * h))
	end
	local dapple = {} -- spots of sun that fall through the leaves
	for i, q in { { 1.9, -0.9, 1.5 }, { 0.6, 1.9, 1.2 }, { 3.3, 0.7, 1.3 }, { -0.8, -1.7, 1.1 }, { 1.3, 2.9, 1 } } do
		dapple[i] = k.patch(V(q[3], 0.04, q[3]), RGB(255, 236, 150), CF(at(q[1], (Q + q[2]) * S, 0.12)), 2)
	end
	for i = 1, 4 do -- one soft dark shape: round under the crown (1, 2), long behind the trunk (3, 4), each a dense heart in a wider haze
		shade[i] = k.patch(V(1, 0.03, 1), RGB(6, 26, 26), CF(c.Foot), 1)
	end
	local function shadow(t) -- (before the cut a breath of it lies there already: a picture is loaded only once it is on screen, and it popped up late)
		local crown = 3.5 * (1 - 0.42 * out((t - SWELL[1] - 0.05) / 0.22) - 0.1 * smooth((t - SWELL[1] - 0.3) / 0.6)) * (1 - out((t - SWELL[2] - 0.05) / 0.25))
		local far = track(t, { { SWELL[2], 4.7 }, { K - 0.5, 1.2 }, { K - 0.3, 0.62 }, { GONE - 0.02, 0.5 }, { GONE, 0 } }) -- how far behind and before him the strip still reaches
		for i, d in shade do
			local much = if i % 2 == 1 then 1.5 else 2.3
			local wide, deep = 2 * crown * much, 1.85 * crown * much
			if i > 2 then
				wide, deep = 1.25 * much, (2 * far + 0.9) * (if i == 3 then 1.25 else 1.5)
			end
			d.Transparency = if t < TREE then 0.97 elseif t >= GONE or i < 3 and crown < 0.1 then 1 elseif i % 2 == 1 then 0.05 else 0.3
			local p = d.Parent
			p.Size = V(math.max(wide, 0.05), 0.03, math.max(deep, 0.05)) * h
			k.move(p, CFrame.lookAlong(at(-0.1, Q * S, 0.06 + 0.012 * i), F))
		end
	end
	local function tree(t, dt)
		for _, q in leaves do
			local u = math.clamp((t - q.From) / 0.34, 0, 1)
			q.P.Transparency = if u >= 1 or t < TREE then 1 else 0 -- it stands there from the cut on, not in the player's own picture
			if u < 1 then
				q.P.Size = V(q.Size, q.Size, q.Size) * (h * (1 - 0.85 * u * u))
				q.P.Color = q.Color:Lerp(COAL, math.min(3 * u, 1)):Lerp(BLACK, math.max(2 * u - 1, 0))
			end
		end
		for i, d in dapple do
			d.Transparency = if t < TREE then 1 else 0.35 + 0.65 * smooth((t - SWELL[1]) / 0.4) + 0.08 * math.sin(5 * t + 2 * i)
		end
		-- it chars from bark to coal, and embers glow in its seams
		local coal, hot = smooth((t - THIN) / (K - THIN)), smooth((t - THIN + 0.25) / 0.5)
		local function burns(b, i, clear)
			b.P.Color = if b.Hot then EMBERS:Lerp(RGB(255, 206, 110), 0.5 + 0.5 * math.sin(7 * t + 1.7 * i)) else WHITE:Lerp(RGB(118, 100, 108), coal)
			b.P.Transparency = if b.Hot then math.max(clear, 1 - hot) else clear
		end
		for i, b in roots do
			burns(b, i, if t < TREE or t > BARE then 1 else 0)
			if t > GONE and t <= BARE then
				k.move(b.P, b.P.CFrame - U * (6 * h * dt))
			end
		end
		for _, q in logs do
			local x = t - GONE - 0.02 * (6 - q.I)
			for _, b in q.Bits do
				burns(b, q.I, if t < TREE or t > BARE then 1 else 0) -- (the next picture has another place for the lens: nothing is left of it)
				if x > 0 and t <= BARE then -- block by block it falls into itself
					local side = CFrame.fromAxisAngle(U, 2.4 * q.I)
					k.move(b.P, q.At * CF(0, -math.min(14 * x * x, 1.02 * q.I - 0.7 - 0.12 * (q.I % 3)) * h, 0) * side * CF(0.5 * h * math.min(3 * x, 1), 0, 0) * ANG(2 * x, 0, 1.4 * x) * b.Off)
				end
			end
		end
	end

	------------------------------------------------------------------------------------------------ the front parts round him

	-- threads of light, each one Beam: a white-hot heart that runs out thin at both ends; every sixth a broad soft band, and embers fly along
	local streaks = {}
	local MID = at(0, Q * S, 2.7)
	local rays = k.part(V(0.2, 0.2, 0.2), WHITE, CF(MID), 1)
	for i = 1, if k.Few then 22 else 40 do
		local a, r = rnd:NextNumber(0, 6.283), 0.5 + 8.5 * math.sqrt(i / 46)
		local g = { Off = right * (r * 1.35 * math.cos(a)) + U * (r * math.sin(a)), Late = rnd:NextNumber(0, 0.42), Fast = rnd:NextNumber(0.85, 1.2), Long = rnd:NextNumber(8, 13) }
		if (MID + g.Off * h).Y < c.Foot.Y + 0.3 then
			g.Off = V(g.Off.X, rnd:NextNumber(-2.3, 4), g.Off.Z)
		end
		local soft, x = i % 6 == 0, Instance.new("Beam")
		g.A, g.B, g.X, g.Wide = Instance.new("Attachment"), Instance.new("Attachment"), x, (if soft then 4.4 else rnd:NextNumber(0.8, 1.9)) * h
		g.A.Parent, g.B.Parent = rays, rays
		x.Attachment0, x.Attachment1, x.Texture, x.TextureMode, x.TextureSpeed = g.A, g.B, (if soft then FXKit.T.beamSoft else FXKit.tex("aura_ray") or FXKit.T.trail) or "", Enum.TextureMode.Stretch, 0
		x.Color = ColorSequence.new(if soft then RGB(255, 190, 90) else RGB(255, 236, 170), if i % 3 == 0 then RGB(255, 128, 40) else RGB(255, 178, 60))
		x.Transparency = if soft then FXKit.seqT({ 0, 1, 0.35, 0.45, 1, 1 }) else FXKit.seqT({ 0, 1, 0.18, 0.1, 0.45, 0, 1, 1 })
		x.Brightness = if soft then 1.5 else 3
		x.LightEmission, x.LightInfluence, x.FaceCamera, x.Segments, x.Enabled, x.Parent = 1, 0, true, 8, false, rays
		table.insert(streaks, g)
	end
	local gust = k.part(V(20, 9, 1), WHITE, CFrame.lookAlong(at(15, Q * S, 3.6), -F), 1)
	local cinders = if FXKit.T.ember then FXKit.emitter(gust, { tex = FXKit.T.ember, life = NumberRange.new(0.5, 0.8), size = FXKit.seq({ 0.3, 0.5, 0.1 }, 0.4), alpha = FXKit.fade(0, 0.1, 0.6), color = FXKit.cs(RGB(255, 240, 180), COAL), speed = NumberRange.new(34, 58),
		spread = Vector2.new(5, 5), light = 1, influence = 0, dir = Enum.NormalId.Front, shape = Enum.ParticleEmitterShape.Box, rate = 150 * FXKit.DeviceScale }) else nil
	local function stream(off, f) -- where a thread of it is: `f` studs before him it still runs straight, then round him and on behind him
		local r = off.Magnitude
		local push = 2.9 * smooth((5.5 - f) / 5) * (1 - 0.45 * smooth((-f - 5) / 12))
		return MID + (off * ((r ^ 2.4 + push ^ 2.4) ^ (1 / 2.4) / r) + F * f) * h
	end
	local FLOOR = c.Foot.Y + 0.15 * h
	local function flow(t)
		local lens = FlightFilm.Now().view.Position
		if cinders then
			cinders.Enabled = t > FRONT - 0.35 and t < BURNT - 0.4
		end
		for _, g in streaks do
			local head = 34 - 62 * g.Fast * (t - FRONT + 0.5 - g.Late)
			local on = t > FRONT - 0.5 + g.Late and head > -22 and t < BURNT
			g.X.Enabled = on
			if on then
				local function thread(f)
					local p = stream(g.Off, f)
					return V(p.X, math.max(p.Y, FLOOR), p.Z)
				end
				local a, b = thread(head), thread(head + g.Long)
				local out0, into = thread(head + 0.8) - a, b - thread(head + g.Long - 0.8)
				g.A.WorldCFrame, g.B.WorldCFrame = CFrame.lookAlong(a, out0) * ANG(0, rad(90), 0), CFrame.lookAlong(b, into) * ANG(0, rad(90), 0) -- a Beam leaves along X
				local long = (b - a).Magnitude
				g.X.CurveSize0, g.X.CurveSize1 = long / 3, long / 3
				local near = (lens - a - (b - a) * math.clamp((lens - a):Dot(b - a) / (long * long), 0, 1)).Magnitude
				local w = g.Wide * smooth((near - 1.2 * h) / (3.4 * h)) -- none lies broad before the lens
				g.X.Width0, g.X.Width1 = w, 0.35 * w
			end
		end
	end

	------------------------------------------------------------------------------------------------ his shadow, burnt into the lawn

	-- a flat piece for each feather of his wings as he carries them (open: over his head they would throw no more than a blot) and for every part of
	-- him, his hair and his hat too, as he stands there in fright; under the big ones a glowing one a little wider, and round it all singed grass
	local SLANT = 0.92 -- studs it is long for each stud he is high
	local big, burnt = {}, {}
	local pair = c.Char:FindFirstChild("ConstellationWings")
	for _, p in if pair then pair:GetDescendants() else {} do
		if p:IsA("BasePart") and p.Transparency < 0.5 and p.Size.Magnitude > 0.6 then
			table.insert(big, p)
		end
	end
	table.sort(big, function(a, b) return a.Size.Magnitude > b.Size.Magnitude end)
	local feathers = math.min(#big, if k.Few then 22 else 40)
	for i = #big, feathers + 1, -1 do
		big[i] = nil
	end
	local him = {}
	for _, d in c.Char:GetChildren() do
		local p = if d:IsA("Accessory") then d:FindFirstChild("Handle") else d
		if p and p:IsA("BasePart") and p.Name ~= "HumanoidRootPart" and p.Transparency < 0.9 and not p:FindFirstChildWhichIsA("WrapLayer") and p.Size.Magnitude < 9 * h then
			table.insert(big, p)
			him[p] = true
		end
	end
	for i = 1, #big do
		for layer = 1, if him[big[i]] or i <= (if k.Few then 12 else 22) then 2 else 1 do
			local p = big[i]:Clone()
			for _, d in p:GetChildren() do
				if not d:IsA("DataModelMesh") then
					d:Destroy()
				end
			end
			local mesh = p:FindFirstChildWhichIsA("SpecialMesh")
			if mesh then
				mesh.TextureId = ""
			end
			if p:IsA("MeshPart") then
				p.TextureID = ""
			end
			p.Name, p.Color, p.Material, p.Transparency, p.LocalTransparencyModifier = "Burnt", if layer == 1 then (if him[big[i]] then RGB(24, 16, 16) else RGB(38, 25, 22)) else COAL, if layer == 1 then Enum.Material.SmoothPlastic else Enum.Material.Neon, 1, 0
			p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
			p.Parent = k.Set
			table.insert(burnt, { P = p, Of = big[i], Mesh = if mesh and mesh.MeshType == Enum.MeshType.FileMesh then mesh else nil, Was = mesh and mesh.Scale, Wide = (if layer == 1 then 0 else 0.24) + (if him[big[i]] then 0.26 else 0), Up = if layer == 2 then 0.13 + 0.0006 * i else 0.18 + 0.001 * i, Rim = layer == 2 }) -- (his clothes make him a little wider than his bones)
		end
	end
	local singed = {
		k.patch(V(19, 0.04, 13), RGB(20, 10, 8), CF(at(-3.2 * SLANT, Q * S, 0.05)), 1),
		k.patch(V(15, 0.05, 10), RGB(255, 116, 34), CF(at(-3.2 * SLANT, Q * S, 0.05)), 2),
	}
	local carried = {} -- in his root's space: the wings taken while he hops, himself as he stands bare in the glare with his arms out
	for at0, own in { [0.6] = false, [OPEN - 0.08] = true } do
		k.go(at0, function()
			for _, p in big do
				if (him[p] == true) == own then
					carried[p] = FlightFilm.Root().CFrame:ToObjectSpace(p.CFrame)
				end
			end
		end)
	end
	local function thrown(v)
		return V(v.X, 0, v.Z) - F * (v.Y * SLANT)
	end
	local function lay(q) -- the flat shape a feather throws
		local held = carried[q.Of]
		local s, cf = q.Of.Size, if held then FlightFilm.Root().CFrame * held else q.Of.CFrame
		local a = { thrown(cf.XVector * s.X), thrown(cf.YVector * s.Y), thrown(cf.ZVector * s.Z) }
		local i, j, most = 1, 2, 1e-3
		for _, ij in { { 1, 2 }, { 1, 3 }, { 2, 3 } } do
			local wide = math.abs(a[ij[1]]:Cross(a[ij[2]]).Y)
			if wide > most then
				i, j, most = ij[1], ij[2], wide
			end
		end
		if a[j].Magnitude > a[i].Magnitude then
			i, j = j, i
		end
		local n = 6 - i - j
		local main = a[i].Unit
		local side = U:Cross(main)
		if side:Dot(a[j]) < 0 then
			side = -side
		end
		local axes, size = {}, {}
		axes[i], axes[j] = main, side
		axes[n] = if (j - i) % 3 == 1 then main:Cross(side) else side:Cross(main)
		size[i] = a[i].Magnitude + 0.5 * math.abs(a[n]:Dot(main)) + q.Wide * h
		size[j], size[n] = most / a[i].Magnitude + 0.5 * math.abs(a[n]:Dot(side)) + q.Wide * h, 0.04
		q.P.Size = V(size[1], size[2], size[3])
		if q.Mesh then -- an old hat's mesh does not follow its part's size
			q.Mesh.Scale = q.Was * q.P.Size / s
		end
		q.P.CFrame = CFrame.fromMatrix(c.Foot + thrown(cf.Position - c.Foot) + U * q.Up, axes[1], axes[2], axes[3])
	end
	local function burn()
		local middle, most = at(-3 * SLANT, Q * S, 0), 1
		for _, q in burnt do
			lay(q)
			q.P.Transparency = 0
			q.Far = (q.P.Position - middle).Magnitude
			most = math.max(most, q.Far)
		end
		for _, q in burnt do -- it goes as it came, feather by feather, from the tips in
			q.Gone = HOME + 0.04 + 0.45 * (1 - q.Far / most)
		end
	end

	------------------------------------------------------------------------------------------------ him

	local away = CFrame.lookAlong(Vector3.zero, -F) -- his back to the sun
	local toLens, side, toBurnt = CFrame.lookAlong(Vector3.zero, F * 0.2 + right), CFrame.lookAlong(Vector3.zero, right), CFrame.lookAlong(Vector3.zero, right - F * 0.8)
	local turns = { { 0.04, k.Was }, { 0.42, c.Home }, { TREE, c.Home }, { TREE + 0.01, toLens }, { SWELL[2] - 0.05, toLens }, { SWELL[2] + 0.22, side }, { BARE, side }, { BARE + 0.01, away }, { BURNT - 0.01, away }, { BURNT, toBurnt }, { HOME, toBurnt }, { HOME + 0.01, c.Home } }
	local HOP = 0.25
	local function hero(t)
		local r, up = track(t, { { TREE, 0 }, { TREE + 0.34, Q }, { BURNT + 0.04, Q }, { BURNT + 0.5, 0 } }), 0
		if t < TREE then
			up = 0.62 * bump(t % HOP, 0, HOP)
		elseif t < TREE + 0.4 then
			up = 1.5 * bump(t, TREE - 0.12, TREE + 0.36)
		elseif t > BURNT + 0.04 and t < BURNT + 0.5 then -- two steps back, off it
			up = 0.4 * bump((t - BURNT - 0.04) % 0.23, 0, 0.23)
		end
		return CF(c.P + (right * r + U * up) * h) * track(t, turns)
	end
	local acts = { { 0, "wayHot", 0.01 }, { TREE - 0.1, "wayLeap", 0.12 }, { TREE + 0.3, "wayCool", 0.26 }, { SWELL[1] + 0.02, "wayOh", 0.14 }, { SWELL[2] + 0.05, "wayPost", 0.2 }, { K - 0.66, "wayCoin", 0.16 },
		{ GONE + 0.02, "wayBare", 0.12 }, { OPEN - 0.06, "wayParasol", 0.26 }, { BURNT + 0.02, "wayBare", 0.16 }, { BURNT + 0.3, if S > 0 then "wayWave" else "wayWave2", 0.18 }, { BURNT + 0.9, "wayShrug", 0.16 }, { HOME + 0.24, "stand", 0.3 } }
	local up = {}

	------------------------------------------------------------------------------------------------ the lens

	local shots = {
		{ At = 0, Cam = { k.near(6.4, 1.5, 0.8), k.near(6.6, 1.9, 1.2) }, Look = { at(0, 0, 2.3), at(0, 0, 3.1) }, Mm = { 21, 23 }, Hand = 0.3, Ease = "InOut", Blend = 0.45 },
		{ At = TREE, Cam = { k.seen(3.4, 13.8 * S, 5.6), k.seen(2.9, 13 * S, 5.4) }, Look = { at(0.8, 2.6 * S, 4.5), at(0.6, 3 * S, 3.4) }, Mm = { 21, 26 }, Hand = 0.25, Ease = "Linear" },
		{ At = THIN, Cam = { k.seen(1.1, 11 * S, 4.6), k.seen(0.6, 10.2 * S, 4.1) }, Look = { at(0.5, Q * S, 3.2), at(0.1, Q * S, 3.2) }, Mm = { 23, 26 }, Hand = 0.2, Ease = "Linear" },
		{ At = BARE, Cam = { k.seen(-8.6, 1.4 * S, 1.2), k.seen(-9.6, 1.7 * S, 1.1) }, Look = { at(0, Q * S, 3.4), at(0, Q * S, 3.1) }, Mm = { 27, 23 }, Hand = 0.4, Ease = "Linear" },
		{ At = BURNT, Cam = { k.seen(-1.4, 13 * S, 7.4), k.seen(-2.2, 12.2 * S, 6.4) }, Look = { at(-2.1, 2 * S, 1.1), at(-1.5, 1.5 * S, 1.9) }, Mm = { 22, 24 }, Hand = 0.2, Ease = "InOut" },
		{ At = HOME, Cam = { c.Low, c.View.Position }, Look = k.homeLook(HOME + 0.2, L), Mm = { 26, c.Lens }, Ease = "InOut" },
	}

	------------------------------------------------------------------------------------------------ light, effects, sound

	local HOT = { { Brightness = 2.6, OutdoorAmbient = RGB(178, 146, 116), Ambient = RGB(130, 104, 86) }, { Brightness = 3.2, OutdoorAmbient = RGB(200, 152, 104), Ambient = RGB(146, 108, 80) }, { Brightness = 3.9, OutdoorAmbient = RGB(216, 156, 96), Ambient = RGB(158, 110, 74) } }
	local T = FXKit.T
	local ash = k.part(V(0.2, 0.2, 0.2), WHITE, CF(at(TRUNK, Q * S, 7)), 1)
	ash.Size = V(6, 2.4, 6) * h
	local embers = if T.ember then FXKit.emitter(ash, { tex = T.ember, life = NumberRange.new(0.6, 1.3), size = FXKit.seq({ 0.5, 0.35, 0.1 }, 0.3), alpha = FXKit.fade(0, 0.05, 0.6), color = FXKit.cs(RGB(255, 214, 120), COAL), speed = NumberRange.new(3, 9),
		spread = Vector2.new(180, 180), accel = V(0, 5, 0), light = 1, influence = 0, shape = Enum.ParticleEmitterShape.Box }) else nil
	local puff = FlightFilm.Fx("EventPuff", FXKit.layers(FlightFilm.Drum(T.smoke or T.dust, 5, NumberRange.new(4, 8), { 0.7, 1.7, 2.4 }, NumberRange.new(0.35, 0.6), FXKit.cs(RGB(255, 250, 236)), { book = if T.smoke then "once" else nil, light = 0.2, influence = 1, alpha = FXKit.fade(0.45, 0.05, 0.3) })))
	puff.part.Size = V(1.4, 0.4, 1.4) * h
	FlightFilm.GroundRing("StormDust", 3, true)
	local back = k.light(SUN)

	k.sound(0.02, "CueEpic", { Land = K, FadeIn = 0.4 })
	k.go(0.05, function() FlightFilm.Light(HOT[1], 0.6) end)
	k.sound(0.05, "EmbersLoop", { For = THIN, FadeIn = 0.2, FadeOut = 0.4, Volume = 0.5 })
	local steps = {}
	for i = 0, 2 do -- a puff of steam under each step, and the lawn glows where he trod
		steps[i] = k.patch(V(2.6, 0.05, 3), COAL, CF(at(0, 0, -3)), 2)
		k.go(HOP * i + 0.02, function()
			steps[i].Parent.CFrame = c.Home + (at(0, 0, 0.04 + 0.004 * i) + c.Home.RightVector * (if i % 2 == 0 then -0.55 else 0.55) * h + c.Home.LookVector * (0.34 * (i - 1) * h))
			steps[i].Transparency = 0.1
			FlightFilm.Emit("EventPuff", CF(at(0, if i % 2 == 0 then 0.5 else -0.5, 0.2)), nil, 0.7)
			c.State.PlaySfx("BodyThud", { Volume = 0.35, Pitch = 1.5 + 0.12 * (i % 2) })
		end)
	end
	k.sound(TREE - 0.08, "WhooshFast", { Volume = 0.7 })
	k.go(TREE + 0.36, function() FlightFilm.Emit("StormDust", CFrame.lookAlong(at(0, Q * S, 0.4), -F), nil, 0.35) end)
	k.sound(TREE + 0.38, "BodyThud", { Volume = 0.6 })
	k.sound(TREE + 0.45, "FeatherFlutter", { Volume = 0.6 })
	for i, t in SWELL do
		k.cue(t, { Shake = { 0.35, 0.25 }, Do = function()
			FlightFilm.Light(HOT[i + 1], 0.25)
			if embers then
				embers:Emit(math.floor((if i == 1 then 46 else 70) * FXKit.DeviceScale))
			end
			c.State.PlaySfx("ForgeWhoomph", { Volume = 0.7 })
			c.State.PlaySfx("FlameCatch", { Volume = 0.8, Pitch = 1.1 - 0.1 * i })
		end })
	end
	k.sound(THIN + 0.05, "Heartbeat", { Volume = 1, Pitch = 1.1 })
	k.go(GONE, function()
		FlightFilm.Emit("EventPuff", CF(at(TRUNK, Q * S, 0.6)), nil, 1.6)
		c.State.PlaySfx("RockDebris", { Volume = 0.6 })
	end)
	k.sound(K + 0.4, "ClothRush", { Volume = 0.5 })
	k.sound(OPEN - 0.05, "WingUnfurl", { Volume = 0.9 })
	k.sound(FRONT - 0.12, "WhooshBig")
	k.go(FRONT - 0.02, function() FlightFilm.Light({ Brightness = 3.8, OutdoorAmbient = RGB(220, 164, 100), Ambient = RGB(158, 114, 74) }, 0.08) end)
	k.go(FRONT + 0.05, burn)
	k.go(BURNT - 0.05, function() FlightFilm.Light({ Brightness = 2.9, OutdoorAmbient = RGB(190, 156, 122), Ambient = RGB(142, 114, 92) }, 0.5) end)
	k.sound(BURNT, "EmbersLoop", { For = 1.1, FadeIn = 0.05, FadeOut = 0.5, Volume = 0.6 })
	k.sound(BURNT + 0.4, "FeatherFlutter", { Volume = 0.4, Pitch = 1.3 })
	k.sound(BURNT + 0.92, "WingFlap", { Volume = 0.9, Pitch = 0.9 })
	k.go(HOME, function() FlightFilm.Day(0, L - HOME) end)
	k.mode(0, "idle")
	k.mode(HOME + 0.3, nil)

	local film
	local function eyes(t)
		return if t < TREE then at(0, 0, 0) + c.Home.LookVector * (2.4 * h) elseif t < SWELL[1] then film.view.Position elseif t < SWELL[2] then at(8 * math.cos(3 * t), (Q + 9) * S, 0) elseif t < K - 0.9 then at(12, (Q + 5) * S, 9)
			elseif t < GONE + 0.1 then at(0.3, (Q + 1.5) * S, 0) elseif t < K + 0.38 then at(-2.6, (Q + 0.4) * S, 0) elseif t < BURNT then film.view.Position elseif t < BURNT + 0.92 then at(-4, Q * S, 0.4) else film.view.Position
	end
	film = k.play(L, shots, { { At = FRONT + 0.02, Speed = 0.3, For = 0.4, In = 0.05, Out = 0.25 } }, function(t, dt)
		tree(t, dt)
		shadow(t)
		flow(t)
		for i, p in steps do
			p.Transparency = math.max(p.Transparency, 0.1 + 0.9 * smooth((t - HOP * i - 0.1) / 0.55))
		end
		c.Put(hero(t))
		-- he alone stays dark while the front passes: the arrival's own light on him is held back
		local sky = workspace:FindFirstChild("EventArrival")
		local rim = sky and t > FRONT and sky:FindFirstChildWhichIsA("Highlight", true)
		if rim then
			rim.Enabled = false
		end
		back(at(4.6, Q * S, 8.6), 14, if t > OPEN and t < BURNT + 0.3 then 2 * smooth((t - FRONT + 0.4) / 0.3) * (1 - smooth((t - BURNT + 0.2) / 0.4)) else 0)
		if t > FRONT + 0.05 then
			local cold = smooth((t - BURNT - 0.1) / 1.1)
			local gone = smooth((t - HOME - 0.1) / 0.5)
			singed[1].Transparency, singed[2].Transparency = 0.25 + 0.75 * gone, 0.35 + 0.4 * cold + 0.25 * gone
			for _, q in burnt do
				if q.Gone then
					q.P.Transparency = smooth((t - q.Gone) / 0.14)
				end
				if q.Rim then
					q.P.Color = COAL:Lerp(RGB(150, 60, 24), cold)
				end
			end
		end
	end, function(t, dt, rig, f)
		table.clear(up)
		if t < TREE then
			local left = math.floor(t / HOP) % 2 == 1
			local u = smooth((t % HOP) / HOP / 0.4)
			BodyPose.Apply(rig, BodyPose.Get(if left then "wayHot" else "wayHot2", rig), 1)
			BodyPose.Apply(rig, BodyPose.Get(if left then "wayHot2" else "wayHot", rig), u)
			if t > TREE - 0.1 then
				BodyPose.Apply(rig, BodyPose.Get("wayLeap", rig), smooth((t - TREE + 0.1) / 0.12))
			end
		else
			if t > THIN and t < GONE then -- on tiptoe, he trembles
				up.RootMove = U * (0.16 * h)
				up.Waist = V(0, 0, 1.6 * math.sin(41 * t) * smooth((t - THIN) / 0.6)) * rad(1)
			elseif t > BURNT + 0.4 and t < BURNT + 0.9 then
				up[if S > 0 then "RArm" else "LArm"] = V(0, 0, 22 * math.sin(25 * (t - BURNT - 0.4))) * rad(1)
			elseif t > FRONT and t < BURNT then
				up.Waist = V(2 * math.sin(50 * t), 0, 1.5 * math.sin(43 * t)) * rad(1)
			end
			act(rig, t, acts, up)
		end
		if t > TREE + 0.34 then
			BodyPose.Ground(rig)
		end
		c.Watch(rig, eyes(t), dt * 14, 40, 34)
		-- his wings: one fans him in the shade, both go in as it shrinks, over his head like a parasol, and up with his shoulders as he shrugs
		local fan, thin, over, shrug = smooth((t - TREE - 0.4) / 0.2) * (1 - smooth((t - SWELL[1]) / 0.12)), smooth((t - SWELL[1]) / 0.2) * (1 - smooth((t - OPEN) / 0.1)), out((t - OPEN) / 0.28) * (1 - smooth((t - BURNT - 0.05) / 0.3)),
			bump(t, BURNT + 0.86, BURNT + 1.5)
		local shake = if t > FRONT and t < BURNT then 2.5 * math.sin(47 * t) else 0
		k.wings(math.max(fan, thin, over, shrug), function(j)
			if over > 0 then
				return if not j.Top then { 0, -14, if j.Outer then 6 else -4 } elseif j.Outer then { -6, -12 + shake, -90 } else { 6, 0, 42 }
			elseif shrug > 0 then
				return if j.Outer then { 0, 4, 20 } else { 0, 8, 34 }
			elseif thin > 0 then
				return if not j.Top then (if j.Outer then { 0, 20, -10 } else { 0, 74, -20 }) elseif t > BARE then (if j.Outer then { 0, 20, -10 } else { 0, 76, 0 }) elseif j.Outer then { 0, 20, -20 } else { 0, 72, -20 }
			end
			return if j.Side * S < 0 then { 0, 30, 6 } elseif j.Outer then { 0, -34 + 22 * math.sin(17 * t), 0 } else { 0, -46 + 12 * math.sin(17 * t + 0.5), 0 }
		end)
	end, function() end)
	if film then
		film.SkyCut = TREE
	end
	return film
end

------------------------------------------------------------------------------------------------ Storm: Zeus draws

poses({
	Buzz = { Waist = V(5), Neck = V(2), LArm = V(8, 0, -40), LElbow = V(26), RArm = V(8, 0, 40), RElbow = V(26), LLeg = V(0, 0, -7), RLeg = V(0, 0, 7) },
	Aside = { Waist = V(2, 0, 12), Neck = V(6), LArm = V(14, 0, -40), LElbow = V(30), RArm = V(24, 0, 78), RElbow = V(24), LLeg = V(18, 0, -10), LKnee = V(-34), RLeg = V(-4, 0, 26), RKnee = V(-8) },
	Huh = { Waist = V(-8, 0, -6), Neck = V(4, 0, 8), LArm = V(24, 0, -44), LElbow = V(72), RArm = V(24, 0, 44), RElbow = V(72), LLeg = V(8, 0, -8), LKnee = V(-14), RLeg = V(-2, 0, 9) },
	Run = { Root = V(-10), Waist = V(-18), Neck = V(20), LArm = V(78, 0, -10), LElbow = V(86), RArm = V(-66, 0, 12), RElbow = V(76), LLeg = V(-42, 0, -3), LKnee = V(-62), RLeg = V(82, 0, 3), RKnee = V(-66) },
	Skid = { Root = V(18), Waist = V(8), Neck = V(-8), LArm = V(66, 0, -62), LElbow = V(18), RArm = V(66, 0, 62), RElbow = V(18), LLeg = V(28, 0, -9), LKnee = V(-16), RLeg = V(38, 0, 9), RKnee = V(-34) },
	Cower = { RootDrop = V(0.42), Waist = V(-40), Neck = V(-14), LArm = V(150, 0, 24), LElbow = V(96), RArm = V(150, 0, -24), RElbow = V(96), LLeg = V(92, 0, -14), LKnee = V(-120), RLeg = V(66, 0, 14), RKnee = V(-116) },
	Pant = { Waist = V(-40), Neck = V(34), LArm = V(58, 0, -4), LElbow = V(10), RArm = V(58, 0, 4), RElbow = V(10), LLeg = V(34, 0, -11), LKnee = V(-42), RLeg = V(34, 0, 11), RKnee = V(-42) },
	Proud = { Waist = V(10), Neck = V(12), LArm = V(-16, 0, -52), LElbow = V(84), RArm = V(-16, 0, 52), RElbow = V(84), LLeg = V(-2, 0, -10), RLeg = V(-2, 0, 10) },
})

local BOLT, EMBER = RGB(170, 226, 255), RGB(255, 96, 28)
-- the wing on the lawn, right side: { aside, forward of a feather's root, the way it points (degrees over the side), its length }. The first five
-- fan out from the wing's wrist, the others hang from its arm
local QUILLS = { { 5, 3.2, 38, 10 }, { 5, 3.2, 16, 10.5 }, { 5, 3.2, -6, 10 }, { 5, 3.2, -28, 8.6 }, { 5, 3.2, -50, 7.2 }, { 3.6, 2.2, -66, 6.4 }, { 2.5, 1.4, -76, 5.4 }, { 1.6, 0.7, -84, 4.4 } }

function EventWays.Storm(c)
	local k = kit(c)
	local h, K = k.H, c.K
	local L = K + 3.3
	local LOOKUP, RUN, STOP, OVER, HOME = 0.7, 1.2, K - 0.1, K + 0.9, K + 2.5 -- the cuts; at RUN he starts to run
	-- when each strikes: under him, where he has stepped to, one step behind him, and all the others at once
	local WHEN = { [0] = 0.95, [7] = 1.36, [8] = 1.5, [4] = 1.64, [6] = 1.82, [-4] = 2.18 }

	-- A = up in the last picture. The whole wing has to lie on even ground: turned, and smaller, until it does
	local A, B, W = nil, nil, 1
	for _, q in { { 0, 0.8 }, { 180, 0.8 }, { 0, 0.68 }, { 180, 0.68 }, { 90, 0.8 }, { -90, 0.8 }, { 45, 0.74 }, { -45, 0.74 }, { 135, 0.74 }, { -135, 0.74 }, { 0, 0.55 }, { 180, 0.55 } } do
		local a = ANG(0, rad(q[1]), 0) * k.F
		local b, off = a:Cross(U), 0
		for _, side in { 1, -1 } do
			for _, f in QUILLS do
				for _, along in { 0.35, 1 } do
					local x, y = side * (f[1] + (1 + f[4] * along) * math.cos(rad(f[3]))) * q[2], (f[2] + (1 + f[4] * along) * math.sin(rad(f[3]))) * q[2]
					local p = a * y + b * x
					local d = k.lawn(p:Dot(k.F), p:Dot(k.R))
					off += if d and math.abs(d) < 0.35 then 0 else 1
				end
			end
		end
		if off <= 3 then
			A, B, W = a, b, q[2]
			break
		end
	end
	if not A then
		k.Set:Destroy()
		return nil
	end
	local function at(a, b, u)
		return c.Foot + (A * a + B * b + U * u) * h
	end
	local function seen(a, b, u)
		local p = A * a + B * b
		return k.seen(p:Dot(k.F), p:Dot(k.R), u)
	end

	------------------------------------------------------------------------------------------------ the strikes and what they leave

	local marks = {} -- by feather, right side +, left side -, 0 = where he stood
	local T = FXKit.T
	local function mark(n, a, b, deg, long)
		local m = { At = WHEN[n] or K, N = n }
		local spot = at(a, b, 0)
		local p = (spot - c.Foot) / h
		local d = k.lawn(p:Dot(k.F), p:Dot(k.R)) or 0
		m.Spot = spot + U * d
		m.CF = CFrame.lookAlong(m.Spot, B * math.cos(rad(deg)) + A * math.sin(rad(deg)))
		m.P = {}
		local lift = 0.05 + 0.012 * (math.abs(n) % 9) -- they lie over each other near the wrist: each at a height of its own
		local wide, deep = 0.86 * W * h, long / 10 * W * h -- (the model is 10 long: a charred feather, embers in its seams)
		for _, q in k.prop("EventBurnt") do
			if not q.Hot then
				q.P.Color = RGB(168, 140, 128) -- the night's violet light on it
			end
			q.Size, q.Off = V(q.Size.X * wide, q.Size.Y * h, q.Size.Z * deep), CF(q.At.X * wide, lift * h + q.At.Y * h, q.At.Z * deep)
			table.insert(m.P, q)
		end
		local under = m.CF * CF(0, 0.07 * h, 0)
		m.Scorch, m.Glow = k.patch(V(6 * W, 0.04, 1.6 * long * W), RGB(14, 8, 8), under, 1), k.patch(V(4 * W, 0.05, 1.2 * long * W), RGB(255, 110, 30), under, 2) -- the lawn is singed round it, and lit by its embers
		local puff = k.part(V(1.2, 0.2, long * 0.7), WHITE, m.CF + U * 0.3, 1)
		m.Smoke = if T.smoke and (math.abs(a) > 2.2 or math.abs(b) > 4.5) then FXKit.emitter(puff, { tex = T.smoke, book = "once", life = NumberRange.new(1, 1.7), size = FXKit.seq({ 0.7, 1.7, 2.6 }, 0.3), alpha = FXKit.fade(0.5, 0.12, 0.35), color = FXKit.cs(RGB(150, 150, 178)), speed = NumberRange.new(4, 7), spread = Vector2.new(7, 7),
			light = 0, influence = 0.6, shape = Enum.ParticleEmitterShape.Box, dir = Enum.NormalId.Top, rate = 5 * FXKit.DeviceScale }) else nil
		if m.Smoke then
			m.Smoke.Enabled = false
		end
		marks[n] = m
	end
	mark(0, 0, 0, 90, 2.6)
	for i, q in QUILLS do
		local mid = 1 + q[4] / 2
		local x, y = (q[1] + mid * math.cos(rad(q[3]))) * W, (q[2] + mid * math.sin(rad(q[3]))) * W
		mark(i, y, x, q[3], q[4])
		mark(-i, y, -x, 180 - q[3], q[4])
	end
	local function spotOf(n)
		local p = (marks[n].Spot - c.Foot) / h
		return p:Dot(A), p:Dot(B)
	end

	-- a pool of bolts, each with the burst of light where it meets the lawn
	local bolts, glows = {}, {}
	for i = 1, 11 do
		local p = k.part(V(0.2, 0.2, 0.2), WHITE, CF(at(0, 0, -30)), 1)
		bolts[i] = { B = Shine.Bolt(k.Set, at(0, 0, -40), at(0, 0, -30), { Color = RGB(84, 184, 255), Width = 5 * h, Forks = if k.Few then 0 else 1, Glow = 0.9 }), P = p, Hit = nil, T = -9 }
	end
	for i = 1, 3 do
		glows[i] = k.light(BOLT)
	end
	local clods, nextBolt, nextClod, nextGlow = {}, 0, 0, 0
	for i = 1, if k.Few then 18 else 32 do -- pieces of the lawn, and crumbs of its earth and grass
		local lump = if i % 3 == 1 then k.prop("EventClod")[1] else nil
		local p = if lump then lump.P else FlightFilm.Cloud("Bit", 1, CF(at(0, 0, -30)), if i % 6 == 0 then RGB(126, 204, 84) elseif i % 2 == 0 then RGB(150, 104, 74) else RGB(112, 76, 58))
		if p then
			p.Size *= (if lump then 0.62 + 0.09 * (i % 5) else 0.16 + 0.05 * (i % 5)) * h
			p.Transparency, p.Parent = 1, k.Set
			table.insert(clods, { P = p, T = -9 })
		end
	end
	local rnd = Random.new(5)
	local function strike(m, t, big)
		nextBolt = nextBolt % #bolts + 1
		local b = bolts[nextBolt]
		b.T = t
		b.Shape, b.Burst = 0, if big then 0.4 else 1 -- eleven at once would only be white
		b.Hit = b.Hit or Shine.Halo(b.P, { Color = BOLT, Size = 9 * h, Alpha = 0.8, Star = true }) -- made only now: a film puts out every sign that is there as it begins, and a halo is one to it
		b.B.At(m.Spot - U * 0.3, m.Spot + (U * 36 + CFrame.fromAxisAngle(U, rnd:NextNumber(0, 6.28)).LookVector * 5) * h)
		b.P.CFrame = CF(m.Spot + U * (0.7 * h))
		nextGlow = nextGlow % #glows + 1
		glows[nextGlow](m.Spot + U * 2.5 * h, 24, 1.3)
		glows.T = t
		for _ = 1, if big then 3 else 5 do
			nextClod = nextClod % #clods + 1
			local q, a = clods[nextClod], rnd:NextNumber(0, 6.28)
			q.T, q.From, q.V, q.Spin = t, m.Spot, V(math.cos(a) * rnd:NextNumber(3, 9), rnd:NextNumber(13, 24), math.sin(a) * rnd:NextNumber(3, 9)) * h, rnd:NextNumber(4, 14)
		end
	end
	local function burn(t)
		for _, b in bolts do
			local x = t - b.T
			if x >= 0 and x < 0.3 and b.Shape < math.floor(x / 0.1) then -- it leaps into another shape twice while it stands
				b.Shape = math.floor(x / 0.1)
				b.B.Again()
			end
			b.B.Show(if x < 0 or x > 0.3 then 0 else 1 - math.clamp((x - 0.14) / 0.16, 0, 1))
			if b.Hit then
				b.Hit.Show(if x < 0 or x > 0.24 then 0 else b.Burst * (1 - x / 0.24))
			end
		end
		local lens = FlightFilm.Now().view.Position
		for _, q in clods do
			local x = t - q.T
			q.P.Transparency = if x > 0 and x < 0.95 then smooth((x - 0.7) / 0.25) else 1
			if x > 0 and x < 0.95 then
				local p = q.From + q.V * x - U * (32 * h * x * x)
				k.move(q.P, CF(p.X, math.max(p.Y, q.From.Y + 0.2), p.Z) * ANG(q.Spin * math.min(x, 0.6), q.Spin * x * 0.4, 0))
				if (p - lens).Magnitude < 4.5 * h then
					q.P.Transparency = 1 -- none right before the lens
				end
			end
		end
		for _, m in marks do
			local x = t - m.At
			if x >= 0 then
				local grow, wet = out(x / 0.14), smooth((t - HOME - 0.05 - 0.02 * math.abs(m.N)) / 0.6)
				local heat = 0.5 + 0.5 * math.exp(-1.6 * x) + 0.1 * math.sin(9 * t + m.N)
				for _, q in m.P do
					q.P.Transparency = if q.Hot then wet else smooth((t - HOME - 0.35) / 0.55)
					if q.Hot then
						q.P.Color = EMBER:Lerp(RGB(255, 226, 160), math.clamp(2 * heat - 1, 0, 1)):Lerp(RGB(150, 34, 18), 0.4 * (1 - heat))
					end
					if x < 0.3 then
						q.P.Size = V(q.Size.X, q.Size.Y, q.Size.Z * grow)
						q.P.CFrame = m.CF * CF(q.Off.X, q.Off.Y, q.Off.Z * grow)
					end
				end
				m.Scorch.Transparency = 1 - 0.8 * grow * (1 - smooth((t - HOME - 0.4) / 0.6))
				m.Glow.Transparency = 1 - 0.75 * grow * heat * (1 - wet)
			end
		end
	end

	------------------------------------------------------------------------------------------------ his hair stands on end

	local hair = {}
	for _, a in c.Char:GetChildren() do
		local p = a:IsA("Accessory") and a:FindFirstChild("Handle")
		if p and p:IsA("BasePart") and p.Transparency < 0.9 and (a.AccessoryType == Enum.AccessoryType.Hair or p:FindFirstChild("HairAttachment")) then
			local q = p:Clone()
			for _, d in q:GetChildren() do
				if not (d:IsA("DataModelMesh") or d:IsA("SurfaceAppearance") or d:IsA("Decal")) then
					d:Destroy()
				end
			end
			q.Name, q.Anchored, q.CanCollide, q.CanQuery, q.CanTouch, q.CastShadow, q.Transparency = "Hair", true, false, false, false, false, 1
			q.Parent = k.Set
			local up = p.CFrame:VectorToObjectSpace(c.Char.Head.CFrame.UpVector)
			local axis = if math.abs(up.Y) > 0.7 then V(0, math.sign(up.Y), 0) elseif math.abs(up.X) > 0.7 then V(math.sign(up.X), 0, 0) else V(0, 0, math.sign(up.Z))
			table.insert(hair, { P = q, Of = p, Axis = axis, Clear = p.Transparency, Mesh = q:FindFirstChildWhichIsA("SpecialMesh"), Size = p.Size })
		end
	end
	local function onEnd(t) -- 0 lies as always, 1 stands straight up; in three jerks, and with a tremble
		local jerks = 0.4 * out((t - 0.2) / 0.08) + 0.3 * out((t - 0.36) / 0.08) + 0.3 * out((t - 0.52) / 0.08)
		return jerks * (1 - 0.45 * smooth((t - K - 0.4) / 0.5)) * (1 - smooth((t - HOME - 0.2) / 0.5)) * (1 + 0.05 * math.sin(60 * t))
	end
	local function comb(t)
		local w = onEnd(t)
		for _, q in hair do
			local on = w > 0.01
			q.Of.LocalTransparencyModifier = if on then 1 else 0
			q.P.Transparency = if on then q.Clear else 1
			if on then
				local more = q.Axis * q.Size * q.Axis * (1.15 * w) -- along its own axis only
				if q.Mesh then
					q.Mesh.Scale = (q.Mesh:GetAttribute("Was") or q.Mesh.Scale) * (V(1, 1, 1) + V(math.abs(q.Axis.X), math.abs(q.Axis.Y), math.abs(q.Axis.Z)) * (1.15 * w))
				else
					q.P.Size = q.Size + more
				end
				k.move(q.P, q.Of.CFrame * CF(q.Axis * (more.Magnitude / 2)))
			end
		end
	end
	for _, q in hair do
		if q.Mesh then
			q.Mesh:SetAttribute("Was", q.Mesh.Scale)
		end
	end

	------------------------------------------------------------------------------------------------ him

	local a7, b7 = spotOf(7)
	local a6, b6 = spotOf(6)
	local a4, b4 = spotOf(4)
	local steps = { { 0.74, V(0, 0) }, { 0.91, V(b7, a7) }, { RUN, V(b7, a7) }, { 1.46, V(b4, a4) }, { 1.64, V(b6, a6) }, { 1.84, V(0, 0.2) }, { 2.06, V(-b4, a4) }, { K - 0.08, V(0, 0) } }
	local function run(t) -- where he is: to the side, up in the last picture
		local n = 1
		while n < #steps and t >= steps[n + 1][1] do
			n += 1
		end
		local a, b = steps[n], steps[n + 1]
		if t < a[1] or not b then
			return a[2]
		end
		local u = (t - a[1]) / (b[1] - a[1])
		if a[1] < RUN then
			return a[2]:Lerp(b[2], smooth(u))
		end
		local z = steps[n + 2] -- a smooth curve through all the places he runs over
		local p, q = steps[n - 1], if z then z[2] else b[2]
		local d1, d2 = if a[1] == RUN then V() else (b[2] - p[2]) * ((b[1] - a[1]) / (b[1] - p[1])), if z then (q - a[2]) * ((b[1] - a[1]) / (z[1] - a[1])) else (b[2] - a[2]) * 0.6
		local u2, u3 = u * u, u * u * u
		return a[2] * (2 * u3 - 3 * u2 + 1) + d1 * (u3 - 2 * u2 + u) + b[2] * (3 * u2 - 2 * u3) + d2 * (u3 - u2)
	end
	local away = CFrame.lookAlong(Vector3.zero, -A)
	local function hero(t)
		local p = run(t)
		local turn = away
		if t < LOOKUP then
			turn = k.Was:Lerp(c.Home, smooth((t - 0.04) / 0.36))
		elseif t > RUN and t < STOP then
			local d = run(t + 0.03) - run(t - 0.03)
			local way = B * d.X + A * d.Y
			if way.Magnitude > 0.02 then
				turn = away:Lerp(CFrame.lookAlong(Vector3.zero, way), smooth((t - RUN) / 0.12) * (1 - smooth((t - STOP + 0.12) / 0.12)))
			end
		elseif t > HOME then
			turn = c.Home
		end
		local up = 0.5 * bump(t, 0.74, 0.92) + 0.7 * bump(t, 0.95, 1.13) + 0.4 * bump(t, K + 0.02, K + 0.18)
		return CF(c.P + (B * p.X + A * p.Y + U * up) * h) * turn
	end
	local acts = { { 0, "stand", 0.01 }, { 0.2, "wayBuzz", 0.1 }, { 0.72, "wayAside", 0.12 }, { 0.95, "wayHuh", 0.12 },
		{ STOP - 0.04, "waySkid", 0.12 }, { K, "wayCower", 0.12 }, { K + 0.42, "wayPant", 0.2 }, { OVER + 0.25, "stand", 0.25 }, { K + 1.8, "wayProud", 0.25 }, { HOME + 0.2, "stand", 0.35 } }
	local up = {}

	------------------------------------------------------------------------------------------------ the lens

	local function runEye()
		local p = run(FlightFilm.Now().T)
		return seen(-9.4 - 0.12 * math.abs(p.X), 0.55 * p.X, 1.2)
	end
	local function runLook()
		local p = run(FlightFilm.Now().T)
		return at(p.Y, 0.93 * p.X, 3.1)
	end
	local shots = {
		{ At = 0, Cam = { k.near(5.6, 1.5, 3), k.near(4.4, 1.2, 3.7) }, Look = { k.at(0, 0, 4.3), k.at(0, 0, 5.2) }, Mm = { 26, 28 }, Hand = 0.2, Ease = "InOut", Blend = 0.42 },
		{ At = LOOKUP, Cam = { seen(-8.2, -3.8, 1), seen(-10, -2, 1.1) }, Look = { at(0, 0.7, 3.4), at(-0.6, -0.4, 3.2) }, Mm = { 22, 23 }, Hand = 0.35, Ease = "Linear" },
		{ At = RUN, Cam = runEye, Look = runLook, Mm = { 22, 24 }, Roll = { -3, 3 }, Hand = 0.8, Ease = "Linear" },
		{ At = STOP, Cam = { seen(-8.4, 3.2, 1.1), seen(-6.2, 2.2, 1.7) }, Look = { at(0, 0, 3.2), at(0, 0, 2.7) }, Mm = { 21, 25 }, Hand = 0.4, Ease = "Out" },
		{ At = OVER, Cam = { at(-1.3, 0, 10), at(-1.5, 0, 23) }, Look = { at(0, 0, 2.6), at(1.5, 0, 0) }, Mm = { 24, 25 }, Hand = 0.12, Ease = "Out" },
		{ At = HOME, Cam = { c.Low, c.View.Position }, Look = k.homeLook(HOME + 0.35, L), Mm = { 26, c.Lens }, Ease = "InOut" },
	}

	------------------------------------------------------------------------------------------------ light, effects, sound

	local DUSK = { Brightness = 1.7, OutdoorAmbient = RGB(152, 152, 204), Ambient = RGB(120, 120, 164) }
	local NIGHT = { Brightness = 1, OutdoorAmbient = RGB(104, 108, 168), Ambient = RGB(80, 82, 134) }
	local aura = k.part(V(5, 6, 3.4), WHITE, CF(c.P), 1)
	local crackle = if T.lightning or T.bolt then FXKit.emitter(aura, { tex = T.lightning or T.bolt, book = if T.lightning then "random" else nil, life = NumberRange.new(0.07, 0.16), size = NumberSequence.new(0.9, 1.5), alpha = FXKit.fade(0.05, 0.05, 0.6), color = FXKit.cs(RGB(214, 240, 255)), speed = NumberRange.new(0, 1),
		rot = NumberRange.new(0, 360), light = 1, influence = 0, shape = Enum.ParticleEmitterShape.Box, rate = 34 * FXKit.DeviceScale }) else nil
	FlightFilm.GroundRing("StormDust", 3, true)
	FlightFilm.Fx("StormPuff", FXKit.layers(FlightFilm.Drum(T.smoke or T.dust, 5, NumberRange.new(5, 11), { 0.8, 1.9, 2.8 }, NumberRange.new(0.4, 0.7), FXKit.cs(RGB(186, 190, 220)), { book = if T.smoke then "once" else nil, light = 0, influence = 0.8, alpha = FXKit.fade(0.45, 0.05, 0.3) })))

	k.sound(0.02, "CueThunder", { Land = K, FadeIn = 0.4 })
	k.go(0.2, function() FlightFilm.Light(DUSK, 0.8) end)
	for i, t in { 0.2, 0.36, 0.52 } do
		k.sound(t, "CloudCrackle", { Volume = 0.5 + 0.1 * i, Pitch = 1 + 0.16 * i })
	end
	k.sound(0.3, "FeatherFlutter", { Volume = 0.7, Pitch = 1.2 })
	k.sound(0.72, "WhooshFast", { Volume = 0.5 })
	for n, t in WHEN do
		k.cue(t, { Shake = { 0.7, 0.2 }, Do = function()
			strike(marks[n], FlightFilm.Now().T)
			FlightFilm.Emit("StormPuff", CF(marks[n].Spot + U * 0.4))
			c.State.PlaySfx("BoltStrike", { Volume = 0.55, Pitch = 1 + 0.03 * n })
		end })
	end
	for i = 0, 4 do
		k.sound(RUN + 0.02 + 0.2 * i, "BodyThud", { Volume = 0.3, Pitch = 1.3 + 0.1 * (i % 2) })
	end
	k.sound(STOP - 0.04, "HeelSkid")
	k.go(K - 0.1, function() FlightFilm.Light(NIGHT, 0.1) end)
	k.cue(K, { Shake = { 1.2, 0.4 }, Do = function()
		for n, m in marks do
			if not WHEN[n] then
				strike(m, FlightFilm.Now().T, true)
			end
		end
		FlightFilm.Emit("StormDust", CFrame.lookAlong(at(2.5, 0, 0.4), A))
		c.State.PlaySfx("BoltStrike", { Volume = 0.9 })
		c.State.PlaySfx("RockDebris", { Volume = 0.6 })
	end })
	k.sound(K + 0.3, "HairFizz", { Volume = 0.6 }) -- what is left of it in the lawn
	k.sound(K + 0.4, "Hush", { For = OVER - K - 0.3, To = 0.15 })
	k.sound(K + 0.5, "BreathIn", { Volume = 0.8, Pitch = 1.3 })
	k.sound(OVER, "WhooshLow", { Volume = 0.8 })
	k.sound(OVER + 0.3, "ChoirSwell", { For = 1.4, FadeOut = 0.6, Volume = 0.7 })
	k.sound(K + 1.74, "WingUnfurl")
	k.sound(HOME, "WindHiss", { For = 0.8, FadeIn = 0.1, FadeOut = 0.4, Volume = 0.7 })
	k.go(HOME, function() FlightFilm.Day(0, L - HOME) end)
	k.mode(0, "idle")
	k.mode(HOME + 0.3, nil)

	local dry = nil -- the arrival's rain, held back until the marks have been seen
	local film
	film = k.play(L, shots, { { At = K + 0.04, Speed = 0.3, For = 0.4, In = 0.05, Out = 0.25 } }, function(t)
		burn(t)
		comb(t)
		c.Put(hero(t))
		for i = 1, #glows do
			glows[i](nil, nil, if glows.T then 1.3 * math.exp(-11 * math.max(t - glows.T, 0)) else 0)
		end
		for _, m in marks do
			if m.Smoke then
				local thin = m.N % 4 == 0 -- a few go on smoking, thinly
				m.Smoke.Enabled = t > m.At + 0.08 and t < (if thin then HOME else OVER - 0.1)
				if t > OVER and thin then
					m.Smoke.Rate = 1.6
				elseif t > OVER and t < OVER + 0.5 then
					m.Smoke:Clear() -- the front has blown it away: from above one sees the marks
				end
			end
		end
		aura.CFrame = CF(FlightFilm.Root().Position + U * h)
		if crackle then
			crackle.Enabled = t > 0.18 and t < RUN
		end
		local sky = workspace:FindFirstChild("EventArrival")
		local rain = t > OVER - 0.1 and t < HOME and sky and sky:FindFirstChild("Rain", true)
		if rain and rain:IsA("ParticleEmitter") and rain.Enabled then
			dry = rain
			rain.Enabled = false
			rain:Clear()
		elseif dry and t >= HOME then
			dry.Enabled, dry = true, nil
		end
	end, function(t, dt, rig, f)
		table.clear(up)
		if t > 0.2 and t < K then
			up.Waist = V(0, 0, 1.4 * math.sin(58 * t)) * rad(1) -- it tickles
		elseif t > K + 0.42 and t < OVER + 0.35 then -- out of breath
			local s = math.sin(15 * (t - K))
			up.Waist, up.Neck = V(5 * s, 0, 0) * rad(1), V(-4 * s, 0, 0) * rad(1)
			up.LArm, up.RArm = V(-4 * s, 0, 0) * rad(1), V(-4 * s, 0, 0) * rad(1)
		end
		act(rig, t, acts, up)
		local w = smooth((t - RUN) / 0.1) * (1 - smooth((t - STOP + 0.02) / 0.1))
		if w > 0 then
			local p = (t - RUN) / 0.36
			BodyPose.Apply(rig, BodyPose.Get("wayRun", rig), w)
			BodyPose.Apply(rig, BodyPose.Get("wayRun2", rig), w * (0.5 + 0.5 * math.sin(2 * math.pi * p)))
		end
		BodyPose.Ground(rig)
		local x = t - K
		local eyes = if t < LOOKUP then f.view.Position + U * (3 * smooth((t - 0.45) / 0.2)) elseif t < WHEN[0] then at(3, 1, 30) elseif t < RUN then marks[0].Spot
			elseif t < STOP then FlightFilm.Root().CFrame * V(0, 1.4, -9) elseif x < 0.42 then at(-6, 0, 1) elseif t < OVER + 0.2 then f.view.Position elseif x < 1.4 then at(1, -9, 0) elseif x < 1.75 then at(1, 9, 0) else f.view.Position
		c.Watch(rig, eyes, dt * 13, 44, 62)
		-- his feathers: one after the other they snap up; in the run they lie back; under the lens straight over him both open flat, as the marks lie
		local stand, back, wide = 1 - smooth((t - RUN) / 0.15), smooth((t - RUN) / 0.15) * (1 - smooth((t - OVER - 0.2) / 0.3)), out((t - K - 1.74) / 0.3) * (1 - smooth((t - HOME) / 0.02))
		k.wings(if t < 0.2 or t > HOME then 0 else 1, function(j, i)
			local jerk = out((t - 0.24 - 0.045 * i) / 0.07) * stand
			local s = 2.5 * math.sin(55 * t + 2 * i) * stand
			local a = if j.Outer then { 0, 0, 34 * jerk + s } else { 0, 6, (if j.Top then 30 else 62) * jerk + s }
			local b = if back <= 0 then a elseif j.Outer then { 0, 26, -10 } else { 0, 64, -10 }
			local e = if j.Outer then { 0, 0, if j.Top then 4 else -6 } else { 78, 0, if j.Top then -6 else -14 }
			local r = {}
			for n = 1, 3 do
				local v = a[n] + (b[n] - a[n]) * back
				r[n] = v + (e[n] - v) * wide
			end
			return r
		end)
	end, function()
		if dry then
			dry.Enabled = true
		end
		for _, q in hair do
			q.Of.LocalTransparencyModifier = 0
		end
	end)
	if film then
		film.SkyCut = LOOKUP
	end
	return film
end

------------------------------------------------------------------------------------------------ Eclipse: eyes in the dark

poses({
	Hold = { Waist = V(-2), Neck = V(0), LArm = V(14, 0, 36), LElbow = V(54), RArm = V(14, 0, -36), RElbow = V(54), LLeg = V(3, 0, -5), RLeg = V(-3, 0, 5) },
	Peer = { Waist = V(-14, 0, 5), Neck = V(4), LArm = V(66, 0, 34), LElbow = V(50), RArm = V(66, 0, -34), RElbow = V(50), LLeg = V(18, 0, -5), LKnee = V(-24), RLeg = V(-8, 0, 6), RKnee = V(-10) },
	Small = { RootDrop = V(0.52), Waist = V(-34), Neck = V(12), LArm = V(64, 0, 40), LElbow = V(104), RArm = V(64, 0, -40), RElbow = V(104), LLeg = V(98, 0, -9), LKnee = V(-128), RLeg = V(76, 0, 9), RKnee = V(-126) },
	Peek = { RootDrop = V(0.44), Waist = V(-12), Neck = V(24), LArm = V(52, 0, 34), LElbow = V(96), RArm = V(52, 0, -34), RElbow = V(96), LLeg = V(92, 0, -9), LKnee = V(-122), RLeg = V(70, 0, 9), RKnee = V(-118) },
	Phew = { RootDrop = V(0.3), Root = V(4), Waist = V(6, 0, 5), Neck = V(8, 0, -9), LArm = V(6, 0, -20), LElbow = V(12), RArm = V(44, 0, -22), RElbow = V(92), LLeg = V(72, 0, -9), LKnee = V(-98), RLeg = V(50, 0, 9), RKnee = V(-90) },
	Watch = { RootDrop = V(0.86), Root = V(4), Waist = V(-10), Neck = V(20), LArm = V(66, 0, -8), LElbow = V(34), RArm = V(66, 0, 8), RElbow = V(34), LLeg = V(96, 0, -12), LKnee = V(-76), RLeg = V(98, 0, 12), RKnee = V(-80) },
})

local GLOW, CREAM, INK = RGB(255, 206, 122), RGB(255, 244, 214), RGB(24, 18, 34)
-- the pets of the hub that come to look: { kind, forward, aside, how high it hangs in the air, its size, the second its eyes open; then where it
-- sits as they watch: forward, aside, on whose head }. The first is the player's own
local GUESTS = { { nil, -2.3, 3.1, 0, 0.8, 1.72, 0.1, 2 }, { "SnowPenguin", -3, -4.6, 0, 0.72, 2.18, 0.4, -2.3 }, { "GravitonHippo", -5, 6.4, 0, 1.15, 2.4, 1.8, 8.4 }, { "SkyChick", -0.6, -5.2, 0, 0.62, 2.52, 1, -4.1 },
	{ "BygoneDodo", -6, -6.6, 0, 1.05, 2.6, 1.6, -9.4 }, { "GumdropFrog", -0.8, 5.6, 0, 0.7, 2.68, 0.9, 4.3 }, { "HollyCardinal", -4.6, -2.4, 3.2, 0.7, 2.74, 1.6, 8.4, 3 }, { "SlumberKoala", -2.2, -8.2, 0, 0.9, 2.8, 0.2, -6.4 },
	{ "MoonRabbit", -7.5, 2.2, 0, 1.1, 2.86, 0.2, 6.2 }, { "WindBunny", -2.4, 9, 0, 0.8, 2.9, -0.6, -8.4 }, { "ThunderOwl", -6.4, 4.2, 3.6, 0.85, 2.94, -0.4, 10.6 } }

function EventWays.Eclipse(c)
	local k = kit(c)
	local at, seen, h, K, F, foot = k.at, k.seen, k.H, c.K, k.F, c.Foot
	local L = K + 4.55
	local BEHIND, FEAR, DARK, FACES, SIT, HOME = 1.45, 3.15, 3.85, K, K + 1.65, K + 3.6
	local pvc = FlightFilm.Get("PetVisualController")
	local even = 0
	for _, q in GUESTS do
		local d = k.lawn(q[2], q[3])
		even += if d and math.abs(d) < 0.4 then 1 else 0
	end
	if not (pvc and type(pvc.SpawnAerialPet) == "function") or even < 8 or k.open(-12, 0.6, 1.7) < 0.75 or k.open(8.6, -1.5, 2) < 0.8 then
		k.Set:Destroy()
		return nil
	end

	------------------------------------------------------------------------------------------------ the pets, and their eyes before them

	pcall(pvc.SpawnRevealPets, {}, CF(foot)) -- a clean table: what an earlier reveal has left is cleared
	local guests, jobs = {}, {}
	for i, q in GUESTS do
		local d, hit = k.lawn(q[2], q[3])
		if d and math.abs(d) < 0.4 and #jobs < (if k.Few then 8 else 11) then
			local spot = at(q[2], q[3], 0) + U * d
			local own = Players.LocalPlayer:GetAttribute("EquippedPetSpecies")
			table.insert(jobs, { Id = q[1] or (if type(own) == "string" and own ~= "" then own else "CloudPuppy"), Spot = spot, Air = q[4] * h, Size = q[5] * h, Open = q[6], I = i, Seat = at(q[7], q[8], 0), On = q[9], Mine = q[1] == nil })
		end
	end
	local function ball(size, color, neon)
		local p = k.part(size, color, CF(foot - U * 30), 1, neon)
		p.Shape = Enum.PartType.Ball
		return p
	end
	local RING = foot + (F * math.cos(rad(25)) + U * math.sin(rad(25))) * 400
	local function base(g, look) -- where it stands, its face to a point
		local p = g.Spot + U * g.Air
		return CFrame.lookAt(p, V(look.X, p.Y, look.Z))
	end
	local function build() -- one a frame, far out of sight
		local g = table.remove(jobs, 1)
		if not g then
			return
		end
		local ok, m = pcall(pvc.SpawnAerialPet, { SpeciesId = g.Id, Scale = 0.5 * g.Size, MutMod = "None", Rarity = "Common" }, CF(foot + k.R * 400 - U * 40), 0, { Walk = true, GroundY = foot.Y })
		if not (ok and m) then
			return
		end
		g.M = m
		local pivot, tall = m:GetPivot(), 0
		pcall(function() tall = m:GetExtentsSize().Y end)
		g.Tall = math.max(tall, 1)
		g.Eyes = {}
		for _, name in { "LidL", "LidR" } do
			local lid = m:FindFirstChild(name, true)
			local spot = if lid then pivot:PointToObjectSpace(lid.Position) else V(if name == "LidL" then -0.3 else 0.3, g.Tall * 0.72, -0.6)
			local wide = math.clamp(if lid then math.max(lid.Size.X, lid.Size.Y, lid.Size.Z) * 2 else 0.6, 0.6 * h, 1.3 * h)
			table.insert(g.Eyes, { At = spot, Wide = wide, White = ball(V(1, 1, 1), CREAM, true), Dark = ball(V(1, 1, 1), INK), Star = ball(V(1, 1, 1), WHITE, true) })
		end
		table.insert(guests, g)
	end
	local function blink(t, g) -- 1 = open; they open round, and blink now and then, each in its own time
		local x = (t * 0.9 + g.I * 0.37) % 1.7
		return out((t - g.Open) / 0.16) * (if x < 0.16 then math.abs(x - 0.08) / 0.08 else 1)
	end
	local function eyes(t, look)
		for _, g in guests do
			local cf = base(g, look)
			local w = if t > FEAR and t < DARK then 0 elseif t > g.Open then blink(t, g) * (1 - smooth((t - FACES) / 0.07)) else 0
			for _, e in g.Eyes do
				local on = w > 0.04
				e.White.Transparency, e.Dark.Transparency, e.Star.Transparency = if on then 0 else 1, if on then 0 else 1, if on then 0 else 1
				if on then
					local p = cf * e.At
					local turn = CFrame.lookAt(p, look)
					local s = e.Wide
					-- a ball is round in all three ways: three of them, one before the other, and the lids that close are the ball growing small
					e.White.Size, e.Dark.Size, e.Star.Size = V(s, s, s) * (0.35 + 0.65 * w), V(s, s, s) * 0.62 * w, V(s, s, s) * 0.2 * w
					k.move(e.White, turn)
					k.move(e.Dark, turn * CF(0, 0, -0.3 * s))
					k.move(e.Star, turn * CF(-0.13 * s, 0.13 * s, -0.57 * s))
				end
			end
		end
	end

	------------------------------------------------------------------------------------------------ him and his feather

	-- the gold feather of the Chrono Wings' film, its quill between his palms; it shines by itself, and a soft light stands behind it
	local quill, body = {}, Instance.new("Model")
	body.Name, body.Parent = "Feather", k.Set
	for _, q in k.prop("TombFeather") do
		if string.find(q.P.Name, "Heap") then -- (the sand it lies in there)
			q.P:Destroy()
		else
			q.P.Size, q.Off = q.Size * (0.4 * h), CF(q.At.Position * (0.4 * h)) * q.At.Rotation
			q.P.Color, q.P.Parent = if q.Hot then RGB(255, 226, 150) else RGB(255, 240, 214), body
			table.insert(quill, q)
		end
	end
	local shine = Instance.new("Highlight")
	shine.FillColor, shine.OutlineColor, shine.DepthMode, shine.Adornee, shine.Parent = RGB(255, 196, 92), RGB(255, 240, 190), Enum.HighlightDepthMode.Occluded, body, k.Set
	local wick = k.part(V(0.2, 0.2, 0.2), WHITE, CF(foot), 1)
	local halo = nil -- made in its first frame: a film puts out every sign that is there as it begins
	local sparks = if FXKit.T.ember then FXKit.emitter(wick, { tex = FXKit.T.ember, life = NumberRange.new(0.8, 1.5), size = FXKit.seq({ 0.1, 0.16, 0 }, 0.3), alpha = FXKit.fade(0, 0.1, 0.5), color = FXKit.cs(RGB(255, 226, 150), GLOW), speed = NumberRange.new(0.3, 1), accel = V(0, 0.9, 0), rate = 9 * FXKit.DeviceScale }) else nil
	local grip = V(0, 0, -1.45 * h) -- the middle between his hands, in his root's space, as the last frame's body left them
	local face, back = CFrame.lookAlong(Vector3.zero, F), CFrame.lookAlong(Vector3.zero, -F)
	local half = face * ANG(0, rad(-95), 0)
	local turns = { { 0.04, k.Was }, { 0.44, c.Home }, { BEHIND, c.Home }, { BEHIND + 0.01, face }, { 2.3, face }, { 2.75, half }, { 3.1, face * ANG(0, rad(-170), 0) }, { FEAR, back }, { DARK, back }, { DARK + 0.01, face }, { HOME, face }, { HOME + 0.01, c.Home } }
	local function hero(t)
		return CF(c.P) * track(t, turns)
	end
	local acts = { { 0, "stand", 0.01 }, { 0.02, "wayHold", 0.3 }, { 2.2, "wayPeer", 0.3 }, { FEAR + 0.1, "waySmall", 0.34 }, { K + 0.42, "wayPeek", 0.3 }, { K + 0.95, "wayPhew", 0.3 }, { K + 1.4, "wayWatch", 0.35 }, { HOME, "wayPhew", 0.01 }, { HOME + 0.04, "stand", 0.36 } }
	local up = {}

	-- what stands in the valley before the ring as one sees it from the lawn (the rainbow arches): away while the lens looks up over his shoulder
	local STAND = seen(-13.4, 0.6, 1.8)
	local inWay, valley = { Parts = {}, Fx = {} }, {}
	local road = workspace:FindFirstChild("SkyCorridor")
	for _, name in { "SectionGates", "FloatingDecor" } do
		local all = road and road:FindFirstChild(name)
		for _, m in if all then all:GetChildren() else {} do
			for _, q in if m:IsA("Model") then { m } else m:GetChildren() do
				if q:IsA("Model") and q.Name ~= "Gate_1" then
					table.insert(valley, q)
				end
			end
		end
	end
	local function survey() -- a few a frame, long before that picture
		for _ = 1, math.min(#valley, 12) do
			local m = table.remove(valley)
			local cf, size = m:GetBoundingBox()
			local d = cf.Position - STAND
			if d.Magnitude > 1 and math.acos(math.clamp(d.Unit:Dot((RING - foot).Unit), -1, 1)) < rad(20) + math.atan(0.42 * math.max(size.X, size.Y) / d.Magnitude) then
				FlightFilm.Cover(inWay, m)
			end
		end
	end

	-- the dark itself: a bank of black block clouds that rolls up behind him over the lawn; the eyes open in it
	local bank = {}
	for i, q in { { "Puff1", 1.2, -18, -40, 7 }, { "Puff1", 1.2, -17, -13, 7.5 }, { "Puff1", 1.2, -18, 14, 7 }, { "Puff1", 1.2, -17.5, 41, 7.5 }, { "Puff1", 1.4, -24, -28, 20 }, { "Puff1", 1.4, -23, 2, 21 }, { "Puff1", 1.4, -24, 31, 20 },
		{ "Wad1", 1.5, -12.5, -10, 2.4 }, { "Wad2", 1.4, -12, 6, 2 }, { "Wad1", 1.7, -12.5, 19, 2.6 }, { "Wad2", 1.7, -12.5, -23, 2.6 } } do
		local p = FlightFilm.Cloud(q[1], q[2] * h, CF(at(-70, q[4], q[5])), ({ RGB(66, 54, 116), RGB(88, 72, 146), RGB(48, 40, 88) })[i % 3 + 1])
		if p then
			p.Transparency, p.Parent = 1, k.Set
			table.insert(bank, { P = p, F = q[3], R = q[4], U = q[5], I = i, Turn = ANG(0, rad(180 * (i % 2)), 0) })
		end
	end
	local function dark(t)
		local gone = smooth((t - K - 0.06) / 0.16) -- behind it the day's sky is still up until K: it stays before it as long
		for _, q in bank do
			local x = smooth((t - 0.45 - 0.06 * (q.I % 4)) / 1.5)
			q.P.Transparency = math.max(1 - smooth((t - 0.4) / 0.4), gone)
			if gone < 1 then
				k.move(q.P, CFrame.lookAlong(at(q.F - 46 * (1 - x) - 0.5 * math.sin(1.3 * t + q.I), q.R + 0.7 * math.sin(0.9 * t + 2 * q.I), q.U + 0.35 * math.sin(1.7 * t + q.I)), F) * q.Turn)
			end
		end
	end

	------------------------------------------------------------------------------------------------ the lens

	local shots = {
		{ At = 0, Cam = { k.near(6.2, 1.8, 3.3), k.near(5, 1.2, 3) }, Look = { at(0, 0, 3.6), at(0, 0, 3.8) }, Mm = { 27, 34 }, Hand = 0.15, Ease = "InOut", Blend = 0.45 },
		{ At = BEHIND, Cam = { seen(6.4, 0.9, 3.4), seen(7.8, 0.6, 3.2) }, Look = { at(-3, 0.8, 3.6), at(-3, 0.1, 3.5) }, Mm = { 29, 23 }, Hand = 0.15, Ease = "Linear" },
		{ At = FEAR, Cam = { seen(-8.2, 1.6, 3.2), seen(-7.6, 1.3, 2.6) }, Look = { at(0, 0, 3.8), at(0, 0, 2.6) }, Mm = { 38, 40 }, Hand = 0.25, Ease = "Linear" },
		{ At = DARK, Cam = { seen(8.8, -1.6, 2.2), seen(8, -1.1, 2) }, Look = { at(-2, 0.2, 2.9), at(-1.6, 0.2, 2.5) }, Mm = { 23, 25 }, Hand = 0.1, Ease = "Linear" },
		{ At = SIT, Cam = { seen(-12.6, 0.8, 1.9), seen(-14.2, 0.5, 1.7) }, Look = { at(14, 0.2, 7.4), at(14, 0.1, 8.2) }, Mm = { 31, 28 }, Hand = 0.1, Ease = "Move" },
		{ At = HOME, Cam = { c.Low, c.View.Position }, Look = k.homeLook(HOME + 0.3, L), Mm = { 26, c.Lens }, Ease = "InOut" },
	}

	------------------------------------------------------------------------------------------------ light, effects, sound

	local GONE = { Brightness = 0.12, OutdoorAmbient = RGB(50, 48, 96), Ambient = RGB(38, 36, 78) }
	local BLIND = { Brightness = 0, OutdoorAmbient = RGB(15, 14, 36), Ambient = RGB(11, 10, 30) }
	local NEW = { Brightness = 0.7, OutdoorAmbient = RGB(140, 104, 116), Ambient = RGB(104, 78, 90) }
	local CAMP = { Brightness = 0.2, OutdoorAmbient = RGB(74, 54, 86), Ambient = RGB(54, 40, 66) }
	local Lighting = game:GetService("Lighting")
	local wasEnv, wasSpec = Lighting.EnvironmentDiffuseScale, Lighting.EnvironmentSpecularScale -- the day sky's own light on everything: none in the dark
	local function sky(w)
		Lighting.EnvironmentDiffuseScale, Lighting.EnvironmentSpecularScale = wasEnv * w, wasSpec * w
	end
	local candle, rim, rim2 = k.light(RGB(255, 184, 96)), k.light(RGB(255, 178, 112)), k.light(RGB(255, 196, 150))

	k.sound(0.02, "CueWonder", { Land = K, FadeIn = 0.4 })
	k.go(0.1, function() FlightFilm.Light(GONE, 0.9) end)
	k.sound(0.1, "GlideShimmer", { Volume = 0.5 })
	k.sound(1.2, "Heartbeat", { Volume = 0.7 })
	for i, t in { 1.72, 2.18, 2.4, 2.6, 2.74, 2.86, 2.94 } do -- eyes that open: a small plop each
		k.sound(t, "HueSplat", { Volume = 0.45 + 0.05 * i, Pitch = 1.7 - 0.09 * i })
	end
	k.sound(2.0, "Heartbeat", { Volume = 0.9 })
	k.sound(2.7, "Heartbeat", { Volume = 1, Pitch = 1.1 })
	k.sound(FEAR + 0.06, "BreathIn", { Volume = 0.9 })
	k.sound(FEAR + 0.2, "WingUnfurl", { Volume = 0.6, Pitch = 1.2 })
	k.go(DARK - 0.2, function() FlightFilm.Light(BLIND, 0.15) end)
	k.sound(DARK - 0.2, "CandleOut", { Volume = 0.9 })
	k.go(K, function() FlightFilm.Light(NEW, 0.3) end)
	k.sound(K + 0.3, "CrowdPets", { Volume = 0.6 })
	k.sound(K + 0.55, "PetGreet", { Volume = 0.5 })
	k.sound(K + 1.1, "PetJoy", { Volume = 0.5 })
	k.sound(SIT, "ChoirSwell", { For = HOME - SIT + 0.3, FadeOut = 0.8, Volume = 0.7 })
	k.sound(SIT + 0.15, "Purr", { Volume = 0.8 })
	k.sound(SIT + 0.9, "PetGreet", { Volume = 0.35, Pitch = 0.85 })
	k.go(HOME, function() FlightFilm.Day(0, L - HOME) end)
	k.mode(0, "idle")
	k.mode(HOME + 0.3, nil)

	k.go(SIT, function() FlightFilm.Light(CAMP, 0.05) end)
	local came, sat, left = false, false, false
	local film
	film = k.play(L, shots, {}, function(t, dt, f)
		build()
		survey()
		dark(t)
		k.Dark = t < HOME -- no lamp from the lens' side: it would light the dark, and their backs before the ring
		sky(if t < HOME then 1 - smooth((t - 0.1) / 0.9) else smooth((t - HOME) / (L - HOME)))
		c.Put(hero(t))
		local me = c.P + U * (0.9 * h)
		eyes(t, if t < FEAR then f.view.Position:Lerp(me, 0.5) elseif t < DARK then me else f.view.Position)
		if not came and t > FACES - 0.05 then -- where the eyes were: they look up at the ring
			came = true
			for _, g in guests do
				if g.Air > 0 then
					pvc.SetRevealAir(g.M, true)
				end
				pvc.MoveRevealPet(g.M, base(g, RING), true)
				pvc.SetRevealLook(g.M, RING)
			end
		end
		if came and not sat and t >= SIT then
			sat = true
			local arrival = workspace:FindFirstChild("EventArrival")
			for _, d in if arrival then arrival:GetDescendants() else {} do
				if d:IsA("ImageLabel") and d.Image == FXKit.tex("ui_rays") then -- its rays would lie across the black disc
					d.Visible = false
				end
			end
			for _, g in guests do
				local high = 0
				for _, o in guests do
					high = if o.I == g.On then 0.94 * o.Tall else high
				end
				pvc.SetRevealAir(g.M, false)
				pvc.MoveRevealPet(g.M, CFrame.lookAlong(g.Seat + U * high, F * 6 - k.R * (0.25 * (g.Seat - foot):Dot(k.R) / h)), true)
				pvc.SetRevealPose(g.M, if g.Mine then "lean" else "sit", nil, if g.Mine then 14 else nil)
			end
		end
		if sat and not left and t > HOME then -- off they go, home
			left = true
			for i, g in guests do
				pvc.SetRevealPose(g.M, "stand")
				pvc.SetRevealLook(g.M, nil)
				local way = (g.M:GetPivot().Position - foot) * V(1, 0, 1)
				g.Near = way.Unit:Dot(c.Home.LookVector) > 0.1 -- between him and the lens: gone with the cut
				pvc.RevealWalkTo(g.M, foot + way + way.Unit * (12 + i % 4), 1.7)
			end
		end
		if #guests > 0 then
			pvc.StepReveal(dt)
		end
		if left then
			for _, g in guests do
				if g.M and (g.Near or t > L - 0.3 + 0.02 * (g.I % 5)) then
					pvc.RemoveRevealPet(g.M)
					g.M = nil
				end
			end
			for i = #guests, 1, -1 do
				if not guests[i].M then
					table.remove(guests, i)
				end
			end
		end
		FlightFilm.Hide(inWay, t > SIT and t < HOME)

		-- the feather: it burns low as his heart sinks, and goes out
		local flame = smooth((t - 0.05) / 0.4) * (1 - 0.3 * smooth((t - 2.4) / 0.7)) * (1 - smooth((t - DARK + 0.2) / 0.14)) * (1 + 0.06 * math.sin(23 * t))
		local spot = FlightFilm.Root().CFrame * CF(grip)
		for _, q in quill do
			q.P.Transparency = if flame < 0.03 then 1 else 0
			k.move(q.P, spot * ANG(rad(-10), 0.3 * math.sin(1.7 * t), rad(-30)) * q.Off)
		end
		shine.Enabled, shine.FillTransparency, shine.OutlineTransparency = flame > 0.03, 1 - 0.2 * flame, 1 - 0.9 * flame
		wick.CFrame = spot * CF(0.3 * h, 0.6 * h, -0.12 * h)
		halo = halo or Shine.Halo(wick, { Color = RGB(255, 178, 84), Size = 6 * h, Alpha = 0.55 })
		halo.Show(flame)
		if sparks then
			sparks.Enabled = flame > 0.3
		end
		candle(spot.Position + U * (0.5 * h) + (f.view.Position - spot.Position).Unit * (0.8 * h), 11, 2.8 * flame)
		-- the ring's light from before them: in the front view from behind the lens, in the last one a rim round each of them
		local x = t - K
		if x > 0 and t < SIT then
			rim(at(7, -3, 6), 26, 1.2 * out(x / 0.2))
			rim2(at(3.5, 3, 3), 16, 0.6 * out(x / 0.2))
		elseif t > DARK and t < SIT then -- only eyes, and a breath of light on him
			rim()
			rim2(at(5, 1, 6), 18, 0.35)
		elseif t > SIT and t < HOME then
			rim(at(5, -3, 5.4), 22, 4)
			rim2(at(5, 4.6, 5), 22, 4)
		else
			rim()
			rim2()
		end
	end, function(t, dt, rig, f)
		table.clear(up)
		if t > 2.4 and t < K + 0.4 then -- he trembles
			up.Waist = V(0, 0, 1.5 * math.sin(49 * t)) * rad(smooth((t - 2.4) / 0.6))
		elseif t > SIT then
			up.Waist = V(1.6 * math.sin(2.2 * t), 0, 0) * rad(1)
		end
		act(rig, t, acts, up)
		BodyPose.Ground(rig)
		grip = (c.Tip(rig, { "Root", "Waist", "LArm", "LElbow" }, 0.12 * h) + c.Tip(rig, { "Root", "Waist", "RArm", "RElbow" }, 0.12 * h)) / 2
		local x = t - K
		local eye = if t < 1.1 then FlightFilm.Root().CFrame * V(0, 1.1 * h, -2.8 * h) elseif t < BEHIND then at(0, 0, 4) + c.Home.RightVector * (7 * h) elseif t < 2.25 then at(2.4, 2.6, 3.4) elseif t < FEAR + 0.3 then at(-6, 1.4, 3.4)
			elseif x < 0.4 then at(2, 0, 0.6) elseif x < 0.95 then RING elseif x < 1.35 then at(-0.6, 3, 1.6) elseif t < HOME then RING else c.View.Position
		c.Watch(rig, eye, dt * (if t > 2.2 and t < FEAR then 7 else 12), 40, 34)
		-- his wings: folded behind him, or they would hide the eyes; crossed before him up to his chin in the dark; down as he sits
		local shut, low = smooth((t - FEAR - 0.12) / 0.26) * (1 - smooth((x - 0.42) / 0.34)), smooth((x - 1) / 0.4)
		k.wings(if t > HOME then 1 - smooth((t - HOME) / 0.4) else smooth((t - 0.05) / 0.4), function(j)
			local a = if j.Outer then { 0, 20, -10 } else { 0, 76, if j.Top then 0 else -20 }
			local b = if j.Outer then { 0, if j.Top then -115 else -100, if j.Top then -30 else 0 } else { if j.Top then -20 else 0, -45, if j.Top then -10 else 0 }
			local d = if j.Outer then { 0, 0, -10 } else { if j.Top then 60 else 0, 30, if j.Top then -60 else -30 }
			local r = {}
			for n = 1, 3 do
				local v = a[n] + (b[n] - a[n]) * shut
				r[n] = v + (d[n] - v) * low
			end
			return r
		end)
	end, function()
		FlightFilm.Hide(inWay, false)
		sky(1)
		for _, g in guests do
			if g.M then
				pvc.RemoveRevealPet(g.M)
			end
		end
	end)
	return film
end

------------------------------------------------------------------------------------------------ Frost: see Cine/EventFrost

function EventWays.With(c) -- the kit for a place, and the small tools
	return kit(c), { track = track, act = act, poses = poses, smooth = smooth, out = out, bump = bump }
end

function EventWays.Frost(c, first)
	local films = require(script.Parent:FindFirstChild("EventFrost"))
	return films[if first then "Snowman" else "Sled"](c, EventWays.With(c))
end

return EventWays
