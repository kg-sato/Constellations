--!strict
-- OddsCount (owner, 2026-12-22: "Have a slow / count up reveal(integers only) for the 1 in x counter for the pets"): the line
-- "1 in N" of a reveal, in whole numbers with commas from the first to the last (LuckMath.CountSteps, WholeOneIn). It is set out
-- for its last number before it starts: "1 in" stands still and every digit has a place as wide as the widest, so nothing moves
-- sideways while the digits change.
--   local line = OddsCount.New(parent, { Name, Size, Position, ZIndex, Stroke, Glow, Pair, Swell, Lift })      Swell: how far the last number may swell (1.4); Lift: ems the line rises before it (0.34)
--   line.Show(n)                    the number, at once
--   line.Count(n, seconds, onStep)  counts up to it; onStep(i, all, v, wait) at every number that is seen: the i-th of `all`, the
--                                   seconds until the next. The last one is the landing. Where it seems to stop the line swells
--                                   and trembles, the second time more. Reduced Motion: the count alone, nothing moves with it
--   line.Stop()  line.Alpha(a)  line.Color(c)  line.Frame      (Alpha: 0 shown .. 1 gone)
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme") :: ModuleScript) :: any
local LuckMath = require(Shared:WaitForChild("LuckMath") :: ModuleScript) :: any

local OddsCount = {}

local WORD, SPACE, DIGIT, COMMA = 1.52, 0.3, 0.61, 0.28 -- ems: "1 in", the gap after it, a digit's place, a comma's
local LINE, SIDE = 1.16, 0.1 -- ems: a line's height, what a letter needs on each side
local RISE, FALL = 0.26, 0.06 -- seconds: the line rises before the last number and comes down with it

function OddsCount.New(parent: Instance, o: any): any
	local frame = UITheme.frame(parent, { Name = o.Name or "OddsCount", Transparency = 1, Size = o.Size, Position = o.Position, ZIndex = o.ZIndex })
	local line: any = { Frame = frame }
	local places: { TextLabel } = {}
	local text, last, gone, color = "", "1", 0, nil :: Color3?
	local em, left, lift = 0, 0, 0 -- px, px, ems the whole line stands above its place
	local half = 0 -- px: half the last number's line
	local hop: { number } = {} -- ems each digit stands above its place: a new one drops in

	local function dress(l: TextLabel)
		l.TextTransparency = gone
		if color then
			l.TextColor3 = color
		end
		for _, s in l:GetDescendants() do
			if s:IsA("UIStroke") then
				s.Transparency = gone
			end
		end
	end
	local function letter(name: string, words: string): TextLabel
		local l = UITheme.label(frame, { Name = name, Text = words, ZIndex = o.ZIndex, Stroke = o.Stroke or 0.09, Glow = o.Glow })
		if o.Pair then
			UITheme.gradText(l, o.Pair)
		end
		dress(l)
		return l
	end
	local word = letter("Word", "1 in")

	local function stand(l: TextLabel, x: number, wide: number, up: number)
		local box = frame.AbsoluteSize
		l.Size = UDim2.fromScale((wide + 2 * SIDE) * em / box.X, LINE * em / box.Y)
		l.Position = UDim2.fromScale((left + (x + wide / 2) * em) / box.X, 0.5 - (up + lift) * em / box.Y)
	end
	local function place()
		if em <= 0 then
			return
		end
		stand(word, 0, WORD, 0)
		local x = WORD + SPACE
		for k = 1, #text do
			local wide = if string.sub(text, k, k) == "," then COMMA else DIGIT
			stand(places[k], x, wide, hop[k] or 0)
			x += wide
		end
	end
	-- as big as the last number allows
	local function measure()
		local box = frame.AbsoluteSize
		if box.X < 1 or box.Y < 1 then
			return
		end
		local wide = WORD + SPACE
		for k = 1, #last do
			wide += if string.sub(last, k, k) == "," then COMMA else DIGIT
		end
		em = math.min(box.Y / LINE, box.X / (wide + 2 * SIDE))
		half = wide * em / 2
		left = box.X / 2 - half
		place()
	end
	local function write(s: string, from: number)
		for k = 1, math.max(#s, #text) do
			local c = string.sub(s, k, k)
			local l = places[k]
			if not l then
				l = letter("Place" .. k, "")
				places[k] = l
			end
			if l.Text ~= c then
				l.Text = c
				hop[k] = from
			end
		end
		text = s
	end

	local running: RBXScriptConnection? = nil
	local function halt()
		if running then
			running:Disconnect()
			running = nil
		end
	end
	local scale = Instance.new("UIScale")
	scale.Name, scale.Parent = "PopScale", frame -- (UITheme.pop's own, so that the landing's swell goes on from here)

	function line.Show(n: number)
		halt()
		lift, last = 0, LuckMath.WholeOneIn(n)
		write(last, 0)
		table.clear(hop)
		measure()
	end
	function line.Count(n: number, seconds: number, onStep: ((number, number, number, number) -> ())?)
		local steps, all = LuckMath.CountSteps(n)
		if all <= 0 or seconds <= 0 then
			line.Show(n)
			if onStep then
				onStep(#steps, #steps, n, 0)
			end
			return
		end
		line.Show(1)
		last = LuckMath.WholeOneIn(n)
		measure()
		local at, t = 1, 0
		local still = UITheme.Motion ~= nil and UITheme.Motion.reduced == true
		local swell, tremble = 0, 0
		running = RunService.Heartbeat:Connect(function(dt: number)
			t += dt
			if not frame.Parent then
				halt()
				return
			end
			for k, h in hop do
				hop[k] = h * math.exp(-dt * 16)
			end
			local seen = false
			while steps[at + 1] and t >= steps[at + 1].At / all * seconds - 1e-4 do
				at += 1
				seen = true
			end
			if seen then
				write(LuckMath.WholeOneIn(steps[at].N), if at == #steps or still then 0 else 0.16)
				if at == #steps then -- it swells and settles; a long one only as far as the edge of the screen
					local cam = workspace.CurrentCamera :: Camera
					local room = cam.ViewportSize.X - frame.AbsolutePosition.X - frame.AbsoluteSize.X / 2
					UITheme.pop(frame, math.clamp(room / half, 1, o.Swell or 1.4), 0.3)
				end
			end
			local s = t - seconds
			if s >= 0.45 then
				halt()
			end
			if at < #steps then
				local from = steps[at].At / all * seconds
				local wait = steps[at + 1].At / all * seconds - from
				local held = if wait > 0.4 and at > 2 and not still then (t - from) / wait else 0
				swell += (held * (0.05 + 0.1 * at / #steps) - swell) * math.min(1, dt * 14)
				scale.Scale = 1 + swell
				tremble = 0.5 * swell * math.sin(47 * t)
			else
				tremble = 0
			end
			if still then
				lift = 0
			elseif s < 0 then
				local up = math.clamp((s + RISE + FALL) / RISE, 0, 1)
				local down = math.clamp((s + FALL) / FALL, 0, 1)
				lift = (o.Lift or 0.34) * (up * (2 - up)) * (1 - down * down) + tremble
			else
				lift = if s >= 0.45 then 0 else -0.16 * math.exp(-11 * s) * math.cos(30 * s)
			end
			place()
			if seen and onStep then
				onStep(at, #steps, steps[at].N, if steps[at + 1] then (steps[at + 1].At - steps[at].At) / all * seconds else 0)
			end
		end)
	end
	function line.Stop()
		halt()
		lift, scale.Scale = 0, 1
		table.clear(hop)
		place()
	end
	function line.Alpha(a: number)
		gone = a
		dress(word)
		for _, l in places do
			dress(l)
		end
	end
	function line.Color(c: Color3)
		color = c
		dress(word)
		for _, l in places do
			l.TextColor3 = c
		end
	end
	frame:GetPropertyChangedSignal("AbsoluteSize"):Connect(measure)
	return line
end

return OddsCount
