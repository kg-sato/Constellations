--!nocheck
-- flight_aim: the help in flight and the calm line of wings that nobody steers (src/client/Flight/FlightAim) without Studio:
--     python tools/luau_gate.py flight_aim
-- First what it promises, one by one; then two children with clumsy hands fly the same courses without it and with it; then all 16
-- pairs of wings fly the game's own sky (SpawnPlan, WingsConfig, LuckMath.FlightBudget), with a child's hands, a good player's and with none: how many
-- of the rings each has, and the luck they are (SpawnPlan.RingLuck).
-- Steering, touch and wind are FlightClient.stepFlight's and SpawnPlan's; the course is laid like a section (rings in a walk of
-- 24 x 12 studs, a pickup every fourth ring, a storm cloud every 70 studs).
local FlightAim = require(Flight.FlightAim)
local LuckMath, SpawnPlan = require(RS.Shared.LuckMath), require(RS.Shared.SpawnPlan)
local WingsConfig, WorkshopConfig = require(RS.Config.WingsConfig), require(RS.Config.WorkshopConfig)
-- how far ahead rings are drawn (studs, and seconds of flight), and what FlightServer.onPickup lets pass
local VIEW, VIEW_SECONDS = NUMBER("src/client/CorridorVFXClient.luau", "local AHEAD = "), NUMBER("src/client/CorridorVFXClient.luau", "local VIEW_SECONDS = ")
local FS = "src/server/Systems/FlightServer.luau"
local POS_LAG, SIDE_SLACK = NUMBER(FS, "local POS_LAG = "), NUMBER(FS, "local SIDE_SLACK = ")
local SLOW, STEER_MAX = NUMBER(FS, "local SIDE_SPEED_FLOOR = "), NUMBER(FS, "local STEER_MAX = ")

local failed = 0
local function check(name, ok, text)
	print(string.format("%s %-34s %s", if ok then "PASS" else "FAIL", name, text or ""))
	if not ok then
		failed += 1
	end
end

local function ring(id, s, x, y) return { Id = id, Kind = "Ring", S = s, Ox = x, Oy = y, Radius = 12 } end
local function coin(id, s, x, y) return { Id = id, Kind = "Pickup", S = s, Ox = x, Oy = y, Radius = 8.5 } end
local function storm(id, s, x, y) return { Id = id, Kind = "Cloud", S = s, Ox = x, Oy = y, Radius = 11 } end

-- one flight past the last thing on the way. o.Hand(f) gives the stick, f = where he is. help: false = none, true = Aim Assist, "calm" = Aim
-- Assist and the calm line as soon as the hand is still (the game), "pilot" = the Auto-Launch pass flies
local function fly(o, help)
	local v, dt = o.V, o.Dt or 1 / 60
	local steer = math.clamp(v * 0.6, 46, 146)
	local aim
	local function reach(it) return SpawnPlan.HitRadius(it) + (if it.Kind == "Ring" then SpawnPlan.Swing(v) * (if help == "calm" then FlightAim.Pull(aim) else 1) else 0) end
	local items, clouds, taken = o.Items or {}, o.Clouds or {}, {}
	local function costs(c) return v < SpawnPlan.WIND_SPEED and (not o.Costs or o.Costs(c)) end
	aim = FlightAim.New(items, clouds, taken, reach, costs)
	aim.Auto = o.Auto or 0
	local f = { T = 0, S = o.From or 0, X = o.X or 0, Y = o.Y or 0, Vx = 0, Vy = 0, I = 1, C = 1, V = v, Steer = steer, Items = items, Reach = reach }
	local r = { Got = 0, Rings = 0, Coins = 0, CoinsGot = 0, Hits = 0, Turned = 0, Out = 0, Shake = 0, Far = {}, Help = 0, Refused = 0, Claims = 0, Row = 0, Points = 0 }
	local trace = {}
	local last = math.max(if #items > 0 then items[#items].S else 0, if #clouds > 0 then clouds[#clouds].S else 0)
	while f.S <= last do
		local hx, hy = o.Hand(f, dt)
		local ix, iy = hx, hy
		if help then
			aim.S, aim.Ox, aim.Oy, aim.Vx, aim.Vy, aim.Item, aim.Cloud = f.S, f.X, f.Y, f.Vx, f.Vy, f.I, f.C
			aim.Speed, aim.SteerX, aim.SteerY = v, steer, steer * 0.7
			if help == "calm" then
				ix, iy = FlightAim.Steer(aim, hx, hy, 1, true, dt)
			elseif help == "pilot" then
				ix, iy = FlightAim.Fly(aim, true)
			else
				ix, iy = FlightAim.Step(aim, hx, hy, dt)
			end
			local push = math.max(math.abs(hx), math.abs(hy))
			if ix * hx < 0 and math.abs(hx) >= 0.3 * push or iy * hy < 0 and math.abs(hy) >= 0.3 * push then
				r.Turned += 1
			end
			r.Out = math.max(r.Out, math.abs(ix), math.abs(iy))
			r.Help = math.max(r.Help, math.abs(ix - hx), math.abs(iy - hy))
		end
		local a = 1 - math.exp(-FlightAim.LAG * dt)
		r.Shake += (math.abs(ix * steer - f.Vx) + math.abs(iy * steer * 0.7 - f.Vy)) * a
		f.Vx += (ix * steer - f.Vx) * a
		f.Vy += (iy * steer * 0.7 - f.Vy) * a
		local s, x, y = f.S, f.X, f.Y
		table.insert(trace, { f.T, x, y, math.sqrt(f.Vx ^ 2 + f.Vy ^ 2) })
		f.X, f.Y = math.clamp(x + f.Vx * dt, -100, 100), math.clamp(y + f.Vy * dt, -42, 42)
		f.S += v * dt
		f.T += dt
		local function past(it)
			local u = (it.S - s) / (f.S - s)
			return math.sqrt((x + (f.X - x) * u - it.Ox) ^ 2 + (y + (f.Y - y) * u - it.Oy) ^ 2)
		end
		while items[f.I] and items[f.I].S <= f.S do
			local it = items[f.I]
			local far, isRing = past(it), it.Kind == "Ring"
			r.Far[it.Id] = far
			r[if isRing then "Rings" else "Coins"] += 1
			if isRing then
				r.Row = if far <= reach(it) then r.Row + 1 else 0
				r.Points += if r.Row > 0 then SpawnPlan.RingPoints(r.Row) else 0
			end
			if far <= reach(it) then
				taken[it.Id] = true
				r[if isRing then "Got" else "CoinsGot"] += 1
				for _, lag in { 0.1, 0.25 } do -- what FlightServer.onPickup asks of the claim, which sees him so much later
					local k = #trace
					while k > 1 and trace[k][1] > f.T - lag do k -= 1 end
					local p = trace[k]
					r.Claims += 1
					if math.sqrt((p[2] - it.Ox) ^ 2 + (p[3] - it.Oy) ^ 2) > reach(it) + SIDE_SLACK + math.clamp(p[4], SLOW, STEER_MAX) * POS_LAG then r.Refused += 1 end
				end
			end
			f.I += 1
		end
		while clouds[f.C] and clouds[f.C].S <= f.S do
			if costs(clouds[f.C]) and past(clouds[f.C]) <= 11 then
				r.Hits += 1
			end
			f.C += 1
		end
	end
	r.X, r.Y, r.T, r.Taken = f.X, f.Y, f.T, taken
	return r
end
-- the stick that has him x, y studs beside where he starts, t seconds on
local function to(v, t, x, y)
	local g = math.clamp(v * 0.6, 46, 146) * (t - (1 - math.exp(-FlightAim.LAG * t)) / FlightAim.LAG)
	return x / g, y / (g * 0.7)
end
local function held(x, y) return function() return x, y end end
local SPEEDS = { 60, 100, 180, 250, 370, 490, 950 } -- the last one: the fastest pair with every bonus (WingsConfig.TOP_SPEED)
local function touch(v) return SpawnPlan.HitRadius({ Kind = "Ring", Radius = 12 }, v) end

local function normal() return math.sqrt(-2 * math.log(1 - math.random())) * math.cos(2 * math.pi * math.random()) end
local function course(v)
	local function rnd(a, b) return a + (b - a) * math.random() end
	local items, clouds, x, y, s, n = {}, {}, 0, 0, 45, 0
	while s < v * 14 do
		n += 1
		x, y = math.clamp(x + rnd(-24, 24), -55, 55), math.clamp(y + rnd(-12, 12), -23, 23)
		table.insert(items, ring("r" .. n, s, x, y))
		if n % 4 == 0 then table.insert(items, coin("p" .. n, s + rnd(5, 45), rnd(-47, 47), rnd(-23, 23))) end
		s += (55 + 30 * math.clamp((v - 180) / 120, 0, 1)) * rnd(0.85, 1.25)
	end
	table.sort(items, function(a, b) return a.S < b.S end)
	for k = 2, v * 14 // 70 do table.insert(clouds, storm("c" .. k, k * 70 + rnd(-25, 25), rnd(-70, 70), rnd(-25, 25))) end
	return items, clouds
end

-- what it promises ------------------------------------------------------------------------------------------------------
do
	local a = FlightAim.New({ ring("a", 50, 10, 5) }, { storm("c", 60, 0, 0) }, {}, function() return 18 end, function() return true end)
	a.Speed, a.SteerX, a.SteerY = 100, 60, 42
	for _ = 1, 30 do FlightAim.Step(a, 1, 0.5, 1 / 60) end
	local x, y = FlightAim.Step(a, 0, 0, 1 / 60)
	local x2, y2 = FlightAim.Step(a, 0.05, -0.05, 1 / 60)
	check("no hand, no help", x == 0 and y == 0 and x2 == 0.05 and y2 == -0.05, `gives back {x}, {y} and {x2}, {y2}`)
end
do -- 2026-12-25: hands off, the wings fly a safe line: from anywhere, round the clouds, back to the middle
	math.randomseed(3)
	local hits, plain, n, off, out = 0, 0, 0, 0, 0
	for _, v in { 60, 100, 140, 180, 220, 250 } do
		for _ = 1, 40 do
			local _, clouds = course(v)
			local x, y = 160 * (math.random() - 0.5), 60 * (math.random() - 0.5)
			n += #clouds
			plain += fly({ V = v, X = x, Y = y, Clouds = clouds, Hand = held(0, 0) }, false).Hits
			local r = fly({ V = v, X = x, Y = y, Clouds = clouds, Hand = held(0, 0) }, "calm")
			hits += r.Hits
			out = math.max(out, r.Out)
			off = math.max(off, math.abs(fly({ V = v, X = x, Y = y, Clouds = { storm("far", v * 6, 90, 0) }, Hand = held(0, 0) }, "calm").X))
		end
	end
	check("hands off, round every storm cloud", hits <= 0.002 * n and plain > 0 and out <= 1, `{n} clouds: {plain}>{hits} hits`)
	check("hands off, back to the middle", off < 8, `at most {off} studs beside it after 6 s`)
end
do
	math.randomseed(2)
	local wins, jump = true, 0
	for _, v in SPEEDS do
		for _, auto in { 0, 0.5, 1 } do -- the first five pairs, one between, the last
			local items, clouds = course(v)
			local function new()
				local a = FlightAim.New(items, clouds, {}, function() return touch(v) end, function() return v < SpawnPlan.WIND_SPEED end)
				a.Auto = auto
				a.S, a.Speed, a.SteerX, a.SteerY = v * 2, v, math.clamp(v * 0.6, 46, 146), math.clamp(v * 0.6, 46, 146) * 0.7
				return a
			end
			local a, b = new(), new()
			for _ = 1, 90 do FlightAim.Steer(a, 0, 0, 1, true, 1 / 60) end
			local x, y = FlightAim.Steer(a, 0.7, -0.4, 1, true, 1 / 60) -- the first frame of a hand
			local x2, y2 = FlightAim.Step(b, 0.7, -0.4, 1 / 60)
			wins = wins and x == x2 and y == y2 and FlightAim.Pull(a) == 1
			for _ = 1, 30 do FlightAim.Steer(a, 0.7, -0.4, 1, true, 1 / 60) end
			local lx, ly = FlightAim.Steer(a, 0, 0, 1, true, 1 / 60)
			for _ = 1, 60 do -- and it lets go: from the still stick to the wings' own
				local nx, ny = FlightAim.Steer(a, 0, 0, 1, true, 1 / 60)
				jump = math.max(jump, math.abs(nx - lx), math.abs(ny - ly))
				lx, ly = nx, ny
			end
		end
	end
	check("a hand wins at once", wins, "its first frame is flown as if the wings had never done anything, and the rings come to him as far as ever")
	check("and they take over softly", jump <= 0.05, string.format("the stick moves at most %.3f in a frame", jump))
end
do
	local worst = 0
	for _, v in SPEEDS do
		for _, h in { { -1, 0 }, { -0.6, -0.3 }, { 0, -1 }, { -0.4, -0.9 } } do
			worst = math.max(worst, fly({ V = v, Items = { ring("a", v, 12, 8), coin("b", v * 1.2, 20, 12) }, Hand = held(h[1], h[2]) }, true).Help)
		end
	end
	check("a hand that leads away is free", worst < 1e-6, `the stick is bent by {worst}`)
end
do
	math.randomseed(1)
	local function rnd(a, b) return a + (b - a) * math.random() end
	local turned, out, n = 0, 0, 1500
	for _ = 1, n do
		local v = SPEEDS[math.random(#SPEEDS)]
		local items, clouds = {}, {}
		for i = 1, 6 do table.insert(items, (if math.random() < 0.7 then ring else coin)("i" .. i, v * (0.2 + i * rnd(0.12, 0.2)), rnd(-55, 55), rnd(-23, 23))) end
		for i = 1, 3 do table.insert(clouds, storm("c" .. i, v * (0.3 + i * 0.3), rnd(-70, 70), rnd(-25, 25))) end
		table.sort(items, function(a, b) return a.S < b.S end)
		local hx, hy = rnd(-1, 1), rnd(-1, 1)
		local r = fly({ V = v, Items = items, Clouds = clouds, Hand = function()
			if math.random() < 0.03 then hx, hy = rnd(-1, 1), rnd(-1, 1) end
			return hx, hy
		end, X = rnd(-80, 80), Y = rnd(-30, 30) }, true)
		turned, out = turned + r.Turned, math.max(out, r.Out)
	end
	check("never the other way", turned == 0 and out <= 1, `{n} wild flights, turned round {turned} times, the stick at most {out}`)
end
do
	local text, ok = {}, true
	for _, v in SPEEDS do
		local time = { 0, 0 }
		for h = 1, 2 do
			for i = 1, 30 do
				math.randomseed(i)
				local across
				fly({ V = v, Items = course(v), X = -70, Hand = function(f)
					if not across and f.X >= 70 then across = f.T end
					return 1, 0
				end }, h == 2)
				time[h] += across / 30
			end
		end
		ok = ok and time[2] < 1.4 * time[1]
		table.insert(text, string.format("%.1f>%.1f", time[1], time[2]))
	end
	check("it does not hold him back", ok, "seconds across the corridor through the rings, by speed: " .. table.concat(text, " "))
end
do
	local text, ok, got, plain = {}, true, 0, 0
	for _, v in SPEEDS do
		local far, near = 0, 0
		for _, beside in { -1.2, -0.8, 0.8, 1.2 } do -- the middle of the ring, in touches beside the line his stick takes
			local x = 1.6 * touch(v)
			local hx, hy = to(v, 1, x, 5)
			local o = { V = v, Items = { ring("a", v, x + beside * touch(v), 5) }, Hand = held(hx, hy) }
			local a, b = fly(o, false), fly(o, true)
			far, near, plain, got = far + a.Far.a / 4, near + b.Far.a / 4, plain + a.Got, got + b.Got
		end
		ok = ok and near < 0.75 * far
		table.insert(text, string.format("%.0f>%.0f", far, near))
	end
	check("to the middle of a ring", ok and got >= 26, `of 28 near his line {plain}>{got} caught; studs beside it, by speed: {table.concat(text, " ")}`)
end
do
	local none, plain, wrong = 0, 0, 0
	for _, v in SPEEDS do
		for i = -10, 10 do
			local d, up = touch(v) + 2, 0.3 * math.clamp(v * 0.6, 46, 146) -- just too far apart to have both
			local x = (i + 0.1) * 0.08 * d -- his line leads between them
			local o = { V = v, Items = { ring("a", v, -d, up), ring("b", v + 1, d, up) }, Hand = held(to(v, 1, x, up)) }
			local r = fly(o, true)
			plain += if fly(o, false).Got == 0 then 1 else 0
			none += if r.Got == 0 then 1 else 0
			wrong += if r.Taken[if x < 0 then "b" else "a"] then 1 else 0
		end
	end
	check("two rings side by side", none <= 0.55 * plain and wrong <= 7, `of {7 * 21} flights between them {plain}>{none} have neither, {wrong} the one farther from his line`)
end
do
	local hits, n, plain, got = 0, 0, 0, 0
	for _, v in { 100, 180, 250 } do
		for dir = 0, 7 do
			for _, push in { 0.6, 1 } do
				local hx, hy = math.round(math.cos(dir * math.pi / 4) * push * 100) / 100, math.round(math.sin(dir * math.pi / 4) * push * 100) / 100
				for i = -4, 4 do
					for j = -4, 4 do
						local o = { V = v, Clouds = { storm("c", v * 1.1, i * 12, j * 6) }, Hand = held(hx, hy) }
						n += 1
						plain += fly(o, false).Hits
						hits += fly(o, true).Hits
					end
				end
			end
		end
		for _, x in { 25, 40 } do -- his line leads through the cloud to the ring behind it
			local hx, hy = to(v, 1.35, x, 3)
			local r = fly({ V = v, Items = { ring("a", v * 1.35, x, 3) }, Clouds = { storm("c", v * 1.15, x * 0.83, 2) }, Hand = held(hx, hy) }, true)
			got += r.Got - r.Hits
		end
	end
	check("round a storm cloud", hits == 0 and plain > 0, `{n} clouds before a held stick: {plain}>{hits} hits`)
	check("a ring behind a storm cloud", got == 6, `{got} of 6 flights have the ring and no hit`)
end
do
	local ok, text = true, {}
	for _, v in SPEEDS do
		local hx, hy = to(v, 1, 35, 16)
		local r = fly({ V = v, Items = { ring("a", v, 55, 23) }, Clouds = { storm("c", v * 0.9, 70, 25) }, X = 30, Y = 10, Hand = held(hx, hy) }, true)
		ok = ok and r.Got == 1 and r.Hits == 0
		table.insert(text, string.format("%.0f,%.0f", r.X, r.Y))
	end
	check("a ring at the corridor's edge", ok, "a ring at 55,23 passed at " .. table.concat(text, " "))
end
do
	local got, plain = 0, 0
	for _, v in SPEEDS do
		for _, y in { -9, 9 } do
			local hx, hy = to(v, 1, 20, 4)
			local o = { V = v, Items = { ring("a", v, 14, 4), coin("b", v * 1.25, 30, 4 + y) }, Hand = held(hx, hy) }
			local a, b = fly(o, false), fly(o, true)
			plain, got = plain + a.Got + a.CoinsGot, got + b.Got + b.CoinsGot
		end
	end
	check("a pickup just past a ring", got > plain, `of 28 things {plain}>{got} caught with one push`)
end
do
	local worst, same = 0, 0
	for _, v in SPEEDS do
		for _, h in { { 1, 0 }, { 0.6, 0.5 }, { -0.4, 0.9 } } do
			local o = { V = v, Items = { ring("a", v * 0.8, 15 * h[1], 9), ring("b", v * 1.1, 28 * h[1], 14 * h[2]), coin("c", v * 1.3, 30 * h[1], 20 * h[2]) }, Clouds = { storm("d", v * 1.2, 40 * h[1], 4) }, Hand = held(h[1], h[2]) }
			local a, b, c
			o.Dt = 1 / 30; a = fly(o, true)
			o.Dt = 1 / 60; b = fly(o, true)
			o.Dt = 1 / 144; c = fly(o, true)
			for id in b.Far do
				local w = math.max(math.abs(a.Far[id] - b.Far[id]), math.abs(c.Far[id] - b.Far[id]))
				worst = math.max(worst, w)
			end
		end
	end
	check("30, 60 and 144 frames a second", worst < 6.5, string.format("pass the same things at most %.1f studs apart", worst))
end

-- two children ------------------------------------------------------------------------------------------------------------
-- goes for the next thing he can reach, turns to it 0.25 s late and aims beside it. thumb: sees 0.2 s late, wanders, soon at the
-- rim; keys: all or nothing, 0.15 s late
local function child(who, react)
	local tgt, act, ax, ay, look, hx, hy, wx, wy = nil, 0, 0, 0, 0, 0, 0, 0, 0
	local late, turn = {}, if react then react - (if who == "thumb" then 0.2 else 0.15) else 0.25
	return function(f, dt)
		if not tgt or tgt < f.I then
			local pick
			for j = f.I, math.min(f.I + 13, #f.Items) do
				local it = f.Items[j]
				local left = (it.S - f.S) / f.V
				local room = math.max(0, left - 0.35) * f.Steer * 0.9
				local r = f.Reach(it) * 0.7
				if left > 0.25 and left < 2 and math.abs(it.Ox - f.X) <= room + r and math.abs(it.Oy - f.Y) <= room * 0.7 + r then
					pick = j
					break
				end
			end
			if pick ~= tgt then act = f.T + turn end
			tgt = pick
			if pick then
				local off = if who == "thumb" then 10 else 4
				ax, ay = f.Items[pick].Ox + normal() * off, f.Items[pick].Oy + normal() * off
			end
		end
		local go = tgt ~= nil and f.T >= act
		local ex, ey = if go then ax - f.X else 0, if go then ay - f.Y else 0
		if who == "thumb" then
			wx += normal() * 0.6 * math.sqrt(dt) - wx * 3 * dt
			wy += normal() * 0.6 * math.sqrt(dt) - wy * 3 * dt
			table.insert(late, { f.T + 0.2, if go then math.clamp(ex / 14 + wx, -1, 1) else 0, if go then math.clamp(ey / 14 + wy, -1, 1) else 0 })
		elseif f.T >= look then
			look = f.T + 0.12
			ex, ey = ex - 0.1 * f.Vx, ey - 0.1 * f.Vy
			local kx, ky = if math.abs(ex) > 6 then math.sign(ex) else 0, if math.abs(ey) > 5 then math.sign(ey) else 0
			local both = if kx ~= 0 and ky ~= 0 then 0.7071 else 1
			table.insert(late, { f.T + 0.15, kx * both, ky * both })
		end
		while late[1] and late[1][1] <= f.T do
			hx, hy = late[1][2], late[1][3]
			table.remove(late, 1)
		end
		return hx, hy
	end
end
for _, who in { "thumb", "keys" } do
	for _, v in { 100, 220, 330, 490 } do
		local sum = {}
		for h = 1, 2 do
			local A = { Got = 0, Rings = 0, CoinsGot = 0, Coins = 0, Hits = 0, Shake = 0, T = 0 }
			for i = 1, 60 do
				math.randomseed(i)
				local items, clouds = course(v)
				local r = fly({ V = v, Items = items, Clouds = clouds, Hand = child(who) }, h == 2)
				for k in A do A[k] += r[k] end
			end
			sum[h] = A
		end
		local a, b = sum[1], sum[2]
		local ra, rb, ca, cb = 100 * a.Got / a.Rings, 100 * b.Got / b.Rings, 100 * a.CoinsGot / a.Coins, 100 * b.CoinsGot / b.Coins
		check(`a child flies: {who}, {v} studs/s`, rb >= ra + 2.5 and cb >= ca - 1 and b.Hits <= 0.7 * a.Hits and b.Shake <= a.Shake,
			string.format("rings %.0f>%.0f %%, coins %.0f>%.0f %%, storm hits %.1f>%.1f a flight, sideways jolts %.0f>%.0f", ra, rb, ca, cb, a.Hits / 60, b.Hits / 60, a.Shake / a.T, b.Shake / b.T))
	end
end

-- a good player: sees the next ring at once, leads his own drift, aims 3 studs beside its middle
local function good()
	local tgt, ax, ay = nil, 0, 0
	return function(f)
		if not tgt or tgt < f.I then
			tgt = nil
			for j = f.I, math.min(f.I + 8, #f.Items) do
				local it = f.Items[j]
				local left = (it.S - f.S) / f.V
				local room, r = math.max(0, left - 0.1) * f.Steer, f.Reach(it) * 0.9
				if left > 0.05 and left < 2 and it.Kind == "Ring" and math.abs(it.Ox - f.X) <= room + r and math.abs(it.Oy - f.Y) <= room * 0.7 + r then
					tgt, ax, ay = j, it.Ox + normal() * 3, it.Oy + normal() * 3
					break
				end
			end
		end
		if not tgt then return 0, 0 end
		return math.clamp((ax - f.X - f.Vx * 0.12) / 10, -1, 1), math.clamp((ay - f.Y - f.Vy * 0.12) / 8, -1, 1)
	end
end

-- all 16 pairs --------------------------------------------------------------------------------------------------------------
local FLIGHTS = 120 -- with 24 the share of a pair swings by 6 of 100
local function pair(tier) -- a pair trained as far as it is: what it flies through
	local v, base, _, glide = LuckMath.FlightBudget(tier, 1, tier, 0)
	local from = LuckMath.WarpStart(v, base, tier)
	local w = { V = v, Runs = {} }
	local auto = FlightAim.Auto(tier)
	for i = 1, FLIGHTS do
		local o = { V = v, Auto = auto, From = from, Items = {}, Clouds = {}, Costs = function(c) return c.ZoneId >= tier end }
		for _, it in SpawnPlan.Build(i) do
			if it.S > from and it.S <= base - glide * v * LuckMath.GLIDE_PACE then table.insert(o.Items, it) end
		end
		table.sort(o.Items, function(a, b) return a.S < b.S end)
		for _, c in SpawnPlan.StormClouds() do
			if c.S > from and c.S <= base then table.insert(o.Clouds, c) end
		end
		w.Runs[i] = o
	end
	return w
end
local HANDS = { none = function() return held(0, 0) end, thumb = function() return child("thumb", 0.35) end, keys = function() return child("keys", 0.35) end, good = good }
local function sum(w, who, help)
	local A = { Got = 0, Rings = 0, CoinsGot = 0, Coins = 0, Hits = 0, T = 0, Refused = 0, Claims = 0 }
	local luck = 0
	for i, o in w.Runs do
		math.randomseed(i)
		o.Hand = HANDS[who]()
		local r = fly(o, help)
		for k in A do A[k] += r[k] end
		luck += SpawnPlan.RingLuck(r.Points, r.Rings) / #w.Runs
	end
	A.Share, A.Luck, A.Hits = 100 * A.Got / A.Rings, luck, A.Hits / #w.Runs
	return A
end
local least, most = { none = 100, child = 100, good = 100, pilot = 100 }, { none = 0, child = 0 }
local luckNone, ahead, storms, third, clumsy, seen, refused, claims = { 99, 0 }, 99, 0, {}, 9, 99, 0, 0
local alone, under = {}, 99 -- what each pair has when nobody steers, and how far that is under a child's thumb
print("pair  speed | a ring seen before | nobody steers | a child: thumb, keys | a good player | the pilot of the pass | storm hits a flight: none, thumb, keys")
for tier = 1, #WingsConfig.List do
	local w = pair(tier)
	local none, thumb, keys, pro, pilot = sum(w, "none", "calm"), sum(w, "thumb", "calm"), sum(w, "keys", "calm"), sum(w, "good", "calm"), sum(w, "none", "pilot")
	local see = math.max(VIEW, VIEW_SECONDS * w.V) / w.V
	print(string.format("%4d %6.0f | %16.1f s | %4.0f %% x%.1f | %2.0f %% x%.1f, %2.0f %% x%.1f | %5.0f %% x%.1f | %19.0f %% | %26.2f, %.2f, %.2f", tier, w.V, see,
		none.Share, none.Luck, thumb.Share, thumb.Luck, keys.Share, keys.Luck, pro.Share, pro.Luck, pilot.Share, none.Hits, thumb.Hits, keys.Hits))
	least.none, most.none = math.min(least.none, none.Share), math.max(most.none, none.Share)
	least.child, most.child = math.min(least.child, thumb.Share), math.max(most.child, thumb.Share)
	least.good, least.pilot = math.min(least.good, pro.Share), math.min(least.pilot, pilot.Share)
	luckNone = { math.min(luckNone[1], none.Luck), math.max(luckNone[2], none.Luck) }
	ahead = math.min(ahead, thumb.Luck / none.Luck, keys.Luck / none.Luck)
	alone[tier], under = none.Share, math.min(under, thumb.Share - none.Share, keys.Share - none.Share)
	storms = math.max(storms, thumb.Hits, keys.Hits)
	if tier == 3 then third = { thumb.Share, keys.Share } end
	if tier >= 3 then
		clumsy, seen = math.min(clumsy, thumb.Share / third[1], keys.Share / third[2]), math.min(seen, see)
	end
	check("no hand, no storm cloud: pair " .. tier, none.Hits + pilot.Hits == 0, `{none.Hits + pilot.Hits} hits a flight`)
	for _, r in { none, thumb, keys, pro } do refused, claims = refused + r.Refused, claims + r.Claims end
end
-- the owner's two wishes: "as you increase in upgrades, it slowly because autonomous", and who steers is rewarded
local first, even = { 99, 0 }, true
for tier, share in alone do
	if tier <= 5 then
		first = { math.min(first[1], share), math.max(first[2], share) }
	else
		even = even and share > alone[tier - 1] - 1.5 and share < alone[tier - 1] + 6
	end
end
-- (26 to 31 until 2027-01-02: in the longer first flights the rings have time to wander off the middle they begin beside)
check("nobody steers: about 25, later 50", first[1] >= 18 and first[2] <= 35 and even and alone[16] >= 46 and alone[16] <= 54, string.format("%.0f to %.0f %% of the rings with the first five pairs, evenly up to %.0f %% with the last; x%.1f to x%.1f", first[1], first[2], alone[16], luckNone[1], luckNone[2]))
check("a child always has far more", least.child >= 57 and most.child <= 84 and under >= 15 and ahead >= 1.4, string.format("with its thumb %.0f to %.0f %%; at least %.0f of 100 rings more than letting go, and %.1f times the luck", least.child, most.child, under, ahead))
check("a good player has nearly all", least.good >= 90, string.format("at least %.0f %%", least.good))
check("the Auto-Launch pass on every pair", least.pilot >= 80, string.format("at least %.0f %% of the rings (it gets x%d at most)", least.pilot, SpawnPlan.AUTO_LUCK))
check("no harder with faster wings", clumsy >= 0.85, string.format("a child takes at least %.2f of what it takes with the third pair", clumsy))
check("time to see", seen >= VIEW / 147 - 0.05, string.format("a ring shows at least %.1f s before he is there", seen))
check("a child and the storm clouds", storms <= 0.15, string.format("at most %.2f hits a flight", storms))
check("what he claims, the server grants", refused <= 0.002 * claims, `{refused} of {claims} claims seen 0.1 and 0.25 s late are out of its bounds`)

assert(failed == 0, `{failed} failed`)
print("flight_aim: all passed")
