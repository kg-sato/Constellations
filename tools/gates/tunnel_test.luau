-- Self-check of src/client/Flight/TunnelRules.luau (python tools/studio_lock.py coord -- python tools/studio.py luau tools/gates/tunnel_test.luau)
local src = game:GetService("StarterPlayer").StarterPlayerScripts.Flight:FindFirstChild("TunnelRules")
assert(src, "no TunnelRules module in the place")
local copy = src:Clone() -- a fresh one: Studio keeps the first version it has required
copy.Parent = workspace
local ok, err = pcall(function()
	local Rules = require(copy)
	local r = Rules.New(true, 7)
	local calm = 0
	for _ = 1, 9 do -- the first 20 s of a first visit
		local p = Rules.Next(r)
		calm += p.Seconds
		assert(#p.Storms == 0)
	end
	assert(calm > 20, "the calm start is too short: " .. calm)
	local s = Rules.New(false, 7)
	local caught, seconds, storms, far = 0, 0, 0, 0
	for _ = 1, 400 do
		local lx, ly = s.X, s.Y
		local p = Rules.Next(s)
		assert(#p.Feathers >= 8 and #p.Feathers <= 10)
		assert(#p.Storms <= (if s.Gear <= 2 then 2 else 4))
		for _, c in p.Storms do for _, f in p.Feathers do -- who follows the feathers is never hit
			assert(math.abs(c.T - f.T) > 0.5 or math.sqrt((c.X - f.X) ^ 2 + (c.Y - f.Y) ^ 2) >= 8)
		end end
		for _, i in p.Feathers do assert(math.abs(i.X) <= Rules.REACH and math.abs(i.Y) <= Rules.RISE) end
		for _, i in p.Storms do assert(math.abs(i.X) <= Rules.REACH and math.abs(i.Y) <= Rules.RISE) end
		for i = 2, #p.Feathers do -- a string can be followed: no faster across than two thirds of what the keys steer
			local a, b = p.Feathers[i - 1], p.Feathers[i]
			far = math.max(far, math.sqrt((a.X - b.X) ^ 2 + (a.Y - b.Y) ^ 2) / (b.T - a.T))
		end
		far = math.max(far, math.sqrt((p.Feathers[1].X - lx) ^ 2 + (p.Feathers[1].Y - ly) ^ 2) / 0.6)
		caught += #p.Feathers
		seconds += p.Seconds
		storms += #p.Storms
		s.Gear = s.Gear % 6 + 1
	end
	assert(far < 27, "a string runs away from the player: " .. far)
	assert(caught / seconds > 2.7 and caught / seconds < 3.4, "feathers a second: " .. caught / seconds)
	assert(storms > 400, "storms in 400 phrases: " .. storms)
	local q = Rules.New(false, 1); Rules.Touch(q, 0)
	for _ = 1, 40 do Rules.Catch(q) end
	assert(q.Queue == 12)
	local sent = 0
	for i = 0, 300 do if Rules.Due(q, i / 100) then sent += 1 end end
	assert(sent <= 10 and sent >= 9, "sent " .. sent) -- 3 a second over 3 s, and the first
	q.Gear = 1; Rules.Hit(q); assert(q.Gear == 1 and q.Queue == 0)
	Rules.Answer(q, true, { Gauge = 0, Mega = true }); assert(q.Gear == 2)
	q.Gear = 6; Rules.Answer(q, true, { Gauge = 0, Mega = true }); assert(q.Gear == 6)
	q.Queue, q.Gauge, q.DueAt = 1, 3, 50
	assert(not Rules.Due(q, 51.9, true) and Rules.Due(q, 52.1, true)) -- before the gates the last feather waits and holds the row
	q.Queue, q.Gauge, q.Sent = 1, 14, 0; assert(Rules.Due(q, 60, true)) -- not the one that fills the bar
	q.Queue, q.Sent = 0, 1
	Rules.Due(q, 100); assert(q.Idle) -- no input for 8 s
	Rules.Touch(q, 100.1); assert(not q.Idle)
	Rules.Answer(q, false, { reason = "Too fast" }); assert(q.Queue == 1) -- a refused feather is not lost
	assert(Rules.Caught(4.6, 0, 0) and not Rules.Caught(4.8, 0, 0) and Rules.Caught(6.1, 0, 12))
	assert(Rules.Struck(4, 0) and not Rules.Struck(4.2, 0))
	assert(not select(2, Rules.Offer({ WingSize = 0, TopSpeed = 0, Glide = 0 }, 1, 129)))
	local o, any = Rules.Offer({ WingSize = 1, TopSpeed = 0, Glide = 0 }, 1, 130)
	assert(any and o[1].State == "tier" and o[2].State == "open" and o[2].Cost == 130)
	assert(Rules.Offer({ WingSize = 12, TopSpeed = 11, Glide = 12 }, 12, 28e6)[1].State == "done")
	assert(Rules.Gate(-9) == 1 and Rules.Gate(0) == 2 and Rules.Gate(9) == 3)
	copy:SetAttribute("Said", string.format("%.2f feathers a second, %.1f storms a phrase, fastest string %.0f studs a second", caught / seconds, storms / 400, far))
end)
local said = copy:GetAttribute("Said")
copy:Destroy()
assert(ok, "TUNNEL TEST FAILED: " .. tostring(err))
return "TUNNEL TEST PASS " .. tostring(said)
