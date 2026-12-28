--!strict
--!optimize 2
-- PetEyes (2026-12-28): the eyes of a creature. In the cube look they are real ones: the parts Eye<L|R><n> with their light Eye<..>Glow lie in a hole that the
-- closed lid Lid<L|R><n> covers, and carry how far they can slide in it (LookRight, LookUp; tools/creature_bones.py gaze, written by the installer). They are
-- where the head is about to turn before it follows, look about a little of their own, grow in its own move and its show, and the lids sink halfway while it
-- rests. All eyes of a creature blink together, each creature in its own time. One of the carved look has only lids: it blinks.
--   New(rig, seed) -> Eyes, or nil for one with neither lids nor such eyes
--   Step(E, now, toY, toP, wide, still, lying)     toY, toP = how much farther the head is about to turn (radians, to its left, up); still = it stands
--   Rest(E)                                        all back in place, for one that nobody sees from near
-- E.turn[i] = the slide of part i, E.big[i] = its size against the built one, E.lid = how far the lids are shut (0..1): PetVisualController draws them.
local M = {}
local clamp, exp = math.clamp, math.exp
local TIRED = 10 -- seconds it stands until its lids sink
local HALF = 0.6 -- so far: the upper lid hangs a little even when the eye is open

function M.New(rig: any, seed: number): any
	local parts, balls, lids, s = rig.parts, {}, {}, rig.model:GetScale()
	for i, p in parts do
		if p:GetAttribute("Kind") == "lid" and string.find(p.Name, "^Lid") then
			lids[i] = p.Size
		end
		local right, up = p:GetAttribute("LookRight"), p:GetAttribute("LookUp")
		if right and up then
			table.insert(balls, { i = i, right = right * s, up = up * s })
			for k, q in parts do
				if q.Name == p.Name .. "Glow" then
					table.insert(balls, { i = k }) -- it slides with its eye, and grows with it
				end
			end
		end
	end
	if not next(lids) and #balls == 0 then
		return nil
	end
	local R = Random.new(seed)
	local E = { rig = rig, balls = balls, lids = lids, turn = {}, big = {}, size = {}, R = R, at = 0, on = false, lid = 0, low = 0, stood = 0, blink = -1, blinkAt = 0,
		x = 0, y = 0, gx = 0, gy = 0, glanceAt = 0, w = 0, k = 0, wide = false }
	for _, b in balls do
		E.size[b.i] = parts[b.i].Size
	end
	return E
end

-- shut in 0.07 s, open again after 0.23 s
local function shut(u: number): number
	return if u < 0 then 0 elseif u < 0.07 then u / 0.07 elseif u < 0.11 then 1 elseif u < 0.23 then 1 - (u - 0.11) / 0.12 else 0
end

local function slide(E: any, x: number, y: number)
	if math.abs(x - E.x) + math.abs(y - E.y) < 0.01 then
		return
	end
	E.x, E.y = x, y
	for _, b in E.balls do
		if b.right then
			E.turn[b.i] = CFrame.new(b.right * x + b.up * y)
		end
	end
end

local function grow(E: any, k: number)
	if k == E.k then
		return
	end
	E.k = k
	for _, b in E.balls do
		E.big[b.i] = 1 + 0.16 * k
		E.rig.parts[b.i].Size = E.size[b.i] * E.big[b.i] * (E.rig.sv or 1)
	end
end

function M.Step(E: any, now: number, toY: number, toP: number, wide: boolean, still: boolean, lying: boolean)
	local dt = clamp(now - E.at, 0, 0.1)
	local R = E.R
	if now - E.at > 1 then -- just come near
		E.blinkAt, E.glanceAt, E.stood = now + 3 * R:NextNumber(), now + 2 * R:NextNumber(), 0
	end
	E.at, E.on = now, true
	-- it blinks: every 2 to 5 s, one time in five twice, and after its own move
	if now >= E.blinkAt or E.wide and not wide then
		E.blink, E.blinkAt = 0, now + (if R:NextNumber() < 0.2 then 0.34 else 2.1 + 3.3 * R:NextNumber())
	end
	E.wide = wide
	E.blink = if E.blink >= 0 and E.blink < 0.23 then E.blink + dt else -1
	E.stood = if still and not wide then E.stood + dt else 0
	local tired = not wide and (lying or E.stood > TIRED)
	E.low += ((if tired then HALF else 0) - E.low) * (1 - exp(-dt * (if tired then 2 else 12)))
	E.lid = math.max(E.low, shut(E.blink))
	if #E.balls == 0 then
		return
	end
	local x, y = clamp(-toY / 0.35, -1, 1), clamp(toP / 0.3, -1, 1)
	if now >= E.glanceAt then
		E.glanceAt = now + 0.9 + 2.4 * R:NextNumber()
		if R:NextNumber() < 0.45 then
			E.gx, E.gy = 0, 0
		else
			E.gx, E.gy = 1.6 * R:NextNumber() - 0.8, 1.2 * R:NextNumber() - 0.6
		end
	end
	if math.abs(x) + math.abs(y) < 0.3 and not wide then
		x, y = E.gx, E.gy
	end
	local e = 1 - exp(-dt * 30)
	slide(E, E.x + (x - E.x) * e, E.y + (y - E.y) * e)
	E.w += ((if wide then 1 else 0) - E.w) * (1 - exp(-dt * 12))
	grow(E, math.round(E.w * 8) / 8)
end

function M.Rest(E: any)
	if E.on then
		E.on, E.lid, E.low, E.blink, E.w = false, 0, 0, -1, 0
		slide(E, 0, 0)
		grow(E, 0)
	end
end

return M
