-- Self-check of src/client/Flight/TunnelRules.luau, without Studio: python tools/luau_gate.py tunnel_test
local Rules = require(Flight.TunnelRules)
for _, alone in { false, true } do -- no storm cloud on the first two visits, none while he flies by himself
	local r = Rules.New(not alone, 7)
	assert(r.Idle, "he does not start by himself")
	r.Idle, r.Gear = alone, 6
	for _ = 1, 60 do assert(#Rules.Next(r).Storms == 0) end
end
local s = Rules.New(false, 7); s.Idle = false
local caught, seconds, storms, far, left, right = 0, 0, 0, 0, 0, 0
for _ = 1, 400 do
	local lx = s.X
	local p = Rules.Next(s)
	assert(#p.Coins >= 8 and #p.Coins <= 10)
	assert(#p.Storms <= (if s.Gear < 5 then 1 else 2))
	for _, c in p.Storms do for _, f in p.Coins do -- who follows the coins is never hit, nor who flies half their pull beside them
		assert(math.abs(c.T - f.T) > 0.5 or not Rules.Struck(math.abs(c.X - f.X) - 5.9))
	end end
	for _, i in p.Coins do assert(math.abs(i.X) <= Rules.REACH and math.abs(i.Y) <= Rules.RISE) end
	for _, i in p.Storms do assert(math.abs(i.X) <= Rules.REACH and math.abs(i.Y) <= Rules.RISE) end
	for i = 2, #p.Coins do -- a line can be followed: no faster across than two thirds of what the keys steer
		local a, b = p.Coins[i - 1], p.Coins[i]
		far = math.max(far, math.abs(a.X - b.X) / (b.T - a.T))
	end
	far = math.max(far, math.abs(p.Coins[1].X - lx) / 0.6)
	local l, r = math.huge, -math.huge
	for _, i in p.Coins do l, r = math.min(l, i.X), math.max(r, i.X) end
	left += if l < -15 then 1 else 0
	right += if r > 15 then 1 else 0
	caught += #p.Coins
	seconds += p.Seconds
	storms += #p.Storms
	s.Gear = s.Gear % 6 + 1
end
assert(far < 37, "a line runs away from the player: " .. far)
assert(caught / seconds > 2.7 and caught / seconds < 3.4, "coins a second: " .. caught / seconds)
assert(storms > 150 and storms < 400, "storms in 400 lines: " .. storms)
assert(left > 120 and right > 120, "the lines do not swing from edge to edge: " .. left .. " and " .. right)
local q = Rules.New(false, 1); Rules.Touch(q, 0)
for _ = 1, 40 do Rules.Catch(q) end
assert(q.Queue == 12)
local sent = 0
for i = 0, 300 do if Rules.Due(q, i / 100) then sent += 1 end end
assert(sent <= 10 and sent >= 9, "sent " .. sent) -- 3 a second over 3 s, and the first
q.Gear, q.Queue = 3, 5; Rules.Hit(q); assert(q.Gear == 2 and q.Queue == 5) -- a storm cloud never takes coins
q.Gear, q.Queue = 1, 0; Rules.Hit(q); assert(q.Gear == 1)
Rules.Answer(q, true, { Gauge = 0, Mega = true }); assert(q.Gear == 2)
q.Gear = 6; Rules.Answer(q, true, { Gauge = 0, Mega = true }); assert(q.Gear == 6)
q.Queue, q.Gauge, q.DueAt = 1, 3, 50
assert(not Rules.Due(q, 51.9, true) and Rules.Due(q, 52.1, true)) -- before the gates the last flap waits and holds the row
q.Queue, q.Gauge, q.Sent = 1, 14, 0; assert(Rules.Due(q, 60, true)) -- not the one that fills the bar
q.Queue, q.Sent = 0, 1
Rules.Touch(q, 100); Rules.Due(q, 101.4); assert(not q.Idle)
Rules.Due(q, 101.6); assert(q.Idle and Rules.Wind(q) < Rules.WIND[q.Gear]) -- let go for 1.5 s: he flies by himself, in an easier wind
for _ = 1, 9 do Rules.Catch(q) end
assert(q.Queue == 3 and q.Part == 0) -- a coin is a third of a flap then
Rules.Catch(q); Rules.Touch(q, 102); Rules.Catch(q); assert(q.Queue == 4 and q.Part == 1) -- and a whole one again as soon as he steers; the third is kept
assert(math.abs(Rules.Filled(q) - (q.Gauge + q.Sent + 4 + 1 / 3)) < 1e-6)
q.Queue, q.Part = 0, 0
Rules.Answer(q, false, { reason = "Too fast" }); assert(q.Queue == 1) -- a refused flap is not lost
assert(Rules.Caught(-7.4, 0) and not Rules.Caught(7.6, 0) and Rules.Caught(8.9, 12))
assert(Rules.Struck(-4.9) and not Rules.Struck(5.1))
-- Aim Assist: the last studs to a line, never against his hand, out of a storm cloud's way
assert(Rules.Caught(8.9, 0, true) and not Rules.Caught(8.9, 0))
assert(Rules.Help(0, 0, 4) == 4 and Rules.Help(0, 0, 9) > 0 and Rules.Help(0, 0, 9) < 9 and Rules.Help(0, 0, 13) == 0)
assert(Rules.Help(0, -20, 4) == 0 and Rules.Help(0, 20, 4) == 4 and Rules.Help(0, -3, 4) == 4) -- a hand that only trembles rests
local last = -math.huge
for i = -300, 300 do -- where he aims farther right he never flies farther left
	local at = i / 10 + Rules.Help(i / 10, 0, 5)
	assert(at >= last - 1e-6, "the pull turns his aim round at " .. i / 10)
	last = at
end
for _, d in { 1.5, 3, 5, -1.5, -3, -5 } do -- a storm cloud he would only touch lets him by; at the edge the way past it is on its other side
	assert(not Rules.Struck(d + Rules.Help(d, 0, nil, 0)), "still struck " .. d .. " studs beside a storm cloud")
end
assert(Rules.Help(22, 0, nil, 16.5) > 0 and Rules.Help(22, 0, nil, 20) < 0)
assert(Rules.Help(3, -30, nil, 0) == 0 and Rules.Help(6, 0, 0, 0) >= 0) -- his hand wins, and the line behind the cloud does not
assert(Rules.Lowest({ WingSize = 5, TopSpeed = 2, Glide = 2 }) == 2 and Rules.Lowest({ WingSize = 5, TopSpeed = 3, Glide = 2 }) == 2)
assert(Rules.Lowest({ WingSize = 5, TopSpeed = 3, Glide = 3 }) == 3)
-- one gate, his wings (2026-12-29): the price of all three stats' next level; who had one of them before pays for the others
local function lv(a, b, c) return { WingSize = a, TopSpeed = b, Glide = c, Wings = math.min(a, b, c) } end
assert(not select(2, Rules.Offer(lv(0, 0, 0), 1, 389)))
local o, any = Rules.Offer(lv(1, 0, 0), 1, 260)
assert(any and #o == 1 and o[1].Stat == "Wings" and o[1].State == "open" and o[1].Cost == 260 and o[1].Level == 1)
o = Rules.Offer(lv(0, 0, 0), 1, 390); assert(o[1].State == "open" and Rules.Pick(o) == 1)
o = Rules.Offer(lv(1, 1, 1), 1, 1e9); assert(o[1].State == "tier")
o, any = Rules.Offer(lv(0, 0, 0), 1, 0, { { Stat = "Wings", Level = 1, Cost = 390, At = 0 } }); assert(any and o[1].State == "asked") -- a buy on its way
o = Rules.Offer(lv(1, 1, 1), 2, 3000, { { Stat = "Wings", Level = 1, Cost = 390, At = 0 } }); assert(o[1].State == "open") -- its level is there: it counts no longer
-- a minute by himself against a steered one, at what the server pays (ShopConfig.TrainCeiling): the row at its longest
local Shop = require(RS.Config.ShopConfig)
local function rate(alone: boolean): number
	local m = Rules.New(true, 3)
	local at, due, flaps = 0, {}, 0
	while at < 60 do
		local p = Rules.Next(m)
		for _, c in p.Coins do table.insert(due, at + c.T) end
		at += p.Seconds
	end
	for i = 0, 60 * 60 do
		local now = i / 60
		if not alone then Rules.Touch(m, now) end
		while due[1] and due[1] <= now do table.remove(due, 1); Rules.Catch(m) end
		if Rules.Due(m, now) then flaps += 1 end
	end
	return 1 + flaps / 60 * (Shop.TrainCeiling() - 1) / Shop.Training.FlapRate
end
local slow, fast = rate(true), rate(false)
assert(slow > 2.3 and slow < 3.2 and fast > 1.9 * slow, string.format("by himself %.2f, steered %.2f times standing still", slow, fast))
assert(Rules.Offer(lv(16, 16, 16), 16, 28e9)[1].State == "done")
assert(Rules.Gate(-20) == 1 and Rules.Gate(0) == 1 and Rules.Gate(20) == 1 and Rules.GateX(1) == 0)

-- 2026-12-26 (owner: "make sure that it always follows your mouse / fingers / keys"): one player at the training, frame by frame. The
-- line swings from edge to edge as the coins do, and he is on the spring he flies on in Flight/WindTunnel.
local WIDTH, HEIGHT, HAND = 1920, 1080, 11
local function place(px) return math.clamp((px / WIDTH - 0.5) * 2 * 1.16 * Rules.REACH, -Rules.REACH, Rules.REACH) end
local function player(fps, mouse)
	local p = { H = Rules.Hand(), R = Rules.New(true, 5), T = 0, X = 0, V = 0, Mouse = mouse, Push = 0, Fast = 0, Line = 0 }
	p.H.MouseX, p.H.MouseY = mouse, 500
	local dt = 1 / fps
	function p.Fly(seconds, each)
		for i = 1, math.floor(seconds * fps + 0.5) do
			if each then each(i * dt) end
			p.T += dt
			Rules.Steer(p.H, p.R, p.T, { Push = p.Push, MouseX = p.Mouse, MouseY = p.Mouse and 500, Width = WIDTH, Height = HEIGHT, Speed = 1, X = p.X, Dt = dt })
			Rules.Due(p.R, p.T)
			p.Line = 20 * math.sin(p.T * 1.3)
			local goal = Rules.Goal(p.R, if p.R.Idle then nil else p.H.X, p.Line, dt)
			local n = math.max(1, math.ceil(dt * 60 - 0.01)) -- WindTunnel's spring
			for _ = 1, n do
				p.V += (HAND * HAND * (goal - p.X) - 2 * HAND * p.V) * dt / n
				p.X += p.V * dt / n
			end
			p.Fast = math.max(p.Fast, math.abs(p.V))
		end
		return p
	end
	return p
end
local function near_(what, a, b, most) assert(math.abs(a - b) <= (most or 1), string.format("%s: he is at %.1f, not at %.1f", what, a, b)) end
local fastest = 0
for _, fps in { 30, 60, 144 } do
	local p = player(fps, 960).Fly(4) -- a pointer that nobody has moved yet: he flies by himself
	assert(p.R.Idle)
	near_("by himself", p.X, p.Line, 6)
	p.Mouse = 961; p.Fly(0.6) -- a single pixel
	assert(not p.R.Idle)
	near_("one pixel", p.X, place(961))
	for _, px in { 1900, 20, 1500, 300 } do -- from edge to edge
		p.Mouse = px; p.Fly(0.7)
		near_("a quick pointer", p.X, place(px))
	end
	p.Fly(4, function(t) p.Mouse = 300 + 20 * t end) -- slower than a pixel a frame
	near_("a slow pointer", p.X, place(380))
	p.Fly(4.5) near_("a resting pointer", p.X, place(380)) -- it keeps its place,
	local far = 0
	p.Fly(1, function() far = math.max(far, math.abs(p.V)) end) -- and then he drifts
	assert(p.R.Idle and far < 60, "he does not drift off, he goes at " .. far)
	p.Fly(1.6) near_("back on his line", p.X, p.Line, 6)
	p.Mouse = 381; p.Fly(0.6) near_("the pointer once more", p.X, place(381))
	-- the keys push him from where he is, and the pointer has him again as soon as it moves
	p.Push = 1; p.Fly(0.3); p.Push = 0
	p.Fly(1) near_("a key", p.X, place(381) + 56 * 0.3, 2) -- not back to the pointer
	p.Mouse = 382; p.Fly(0.7) near_("the pointer after the key", p.X, place(382))
	p.Push = -1; p.Fly(1.5, function(t) p.Mouse = 382 + 100 * t end); p.Push = 0 -- both at once: the key
	near_("a key beside a moving pointer", p.X, -Rules.REACH)
	p.Fly(3) assert(p.R.Idle)
	p.Mouse = 1500 -- moved behind a window or a film, where nobody asks for it
	p.T += 8; p.R.Own = 1
	p.Fly(0.7) near_("the pointer after a film", p.X, place(1500))
	fastest = math.max(fastest, p.Fast)

	-- a phone: no pointer; a finger moves him by its own way from where he is
	local q = player(fps, nil).Fly(3)
	local function swipe(finger, from, to, seconds)
		q.Fly(seconds, function(t) Rules.Finger(q.H, finger, from + (to - from) * math.min(1, t / seconds), false) end)
	end
	for n, from in { 5, 700, 1700 } do -- wherever it lies
		local at = q.X
		Rules.Finger(q.H, n, from, true) q.Fly(0.05)
		at = q.H.X
		local way = if at > 0 then -100 else 100
		swipe(n, from, from + way, 0.4) q.Fly(0.5)
		near_("a finger", q.X, at + way / HEIGHT * 110)
		q.H.Fingers[n] = nil
		q.Fly(3) assert(q.R.Idle, "he does not let go of a finger that has gone")
	end
	local function steers(what, finger, from)
		q.Fly(0.05)
		from = if q.H.Fingers[finger] then q.H.Fingers[finger].X else from
		local at, way = q.H.X, if q.H.X > 0 then -150 else 150
		swipe(finger, from, from + way, 0.4) q.Fly(0.4)
		assert(not q.R.Idle and math.abs(q.H.X - at) > 10, what .. " does not steer him")
	end
	Rules.Finger(q.H, "button", 900, true, true) q.Fly(2) assert(q.R.Idle) -- a press on a button steers nothing,
	steers("a finger that began on a button", "button", 900) -- but its way does
	steers("a finger that lay there before", "before", 400)
	Rules.Finger(q.H, "second", 1200, true) steers("the second finger", "second", 1200)
	steers("the first one beside it", "before")
	table.clear(q.H.Fingers) q.Fly(3) assert(q.R.Idle) -- the window lost its focus: no end came
	Rules.Finger(q.H, "new", 1000, true) steers("a new finger after that", "new", 1000)
	fastest = math.max(fastest, q.Fast)
end
assert(fastest < 150, "he jumps: " .. fastest .. " studs a second to the side")
-- the road to the next section (2026-12-31): from every pair of wings and every level, with any speed bonus, it ends, its last step brings him there and the one before does not
do
	local LuckMath, Zones, Wings, Workshop = require(RS.Shared.LuckMath), require(RS.Config.ZonesConfig), require(RS.Config.WingsConfig), require(RS.Config.WorkshopConfig)
	local starts, longest = {}, 0
	for i, z in Zones.List do
		starts[i] = z.StartS
	end
	for _, pct in { 0, 10, 25, 50 } do
		local function flies(t, l)
			return (select(2, LuckMath.FlightBudget(t, 1, "Good", { WingSize = l, TopSpeed = l, Glide = l }, pct)))
		end
		for tier = 1, #Wings.List do
			for level = 0, Workshop.Cap(tier) do
				local r = Rules.Road(tier, level, flies, starts, #Wings.List)
				local what = string.format("wings %d level %d with %d %%", tier, level, pct)
				local t, l, before = tier, level, flies(tier, level)
				for _, step in r.ToGo do
					before = flies(t, l)
					if step == "gate" then
						l += 1
					else
						t += 1
					end
					assert(l <= Workshop.Cap(t), what .. ": a level these wings do not allow")
				end
				if r.Goal then
					assert(before < starts[r.Goal] and flies(t, l) >= starts[r.Goal], what .. ": its last step does not lead there")
					assert(starts[r.Goal - 1] <= flies(tier, level), what .. ": it leaves one out")
					longest = math.max(longest, #r.ToGo)
				end
				assert(r.Done <= level, what .. ": more done than bought")
			end
		end
	end
	print("the road: at most " .. longest .. " steps to the next section")
end
print(string.format("tunnel_test: all passed (%.2f coins a second, %.1f storms a line, fastest line %.0f studs a second; by himself %.2f, steered %.2f times standing still; to the side at most %.0f studs a second)",
	caught / seconds, storms / 400, far, slow, fast, fastest))
