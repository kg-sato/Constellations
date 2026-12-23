--!nocheck
-- LaunchUI (S5, Wave 1; CONTRACTS 8): REF-174 launch power card and the launch bar, driven by FlightClient.
--   Mount(playerGui)  SetPhase("Hidden"|"Aim")  SetPower(pct)  SetDestination(zoneId, distanceS)
--   SetMarker(t)  ShowResult(timing, signedOffset, streak)  Signals: PowerChanged(pct), LaunchPressed(), Cancelled()
-- Aim: power card (wing icon, LAUNCH POWER, value, MAX, X; sky-blue segmented track, white knob with a blue dot,
-- drag with mouse/touch, gamepad DPad / L1 / R1 while the card shows), big lime LAUNCH button and the launch bar beside
-- them. Hidden while a modal is open (LocalPlayer attribute UIModalOpen). Space / ButtonA belong to
-- FlightClient: this module never binds them. Day 17: during Aim a click or tap anywhere off the buttons and the
-- power card launches too (the same LaunchPressed as the LAUNCH button).
-- Wave 3 (GDD 6B): 2+ Perfects in a row show a gold "FLAWLESS?" sticker on the power card; Good and missed stops add the
-- signed direction (TOO EARLY / TOO LATE) under GOOD! or MISS!.
-- 2026-12-22 (owner: "The launch bar, now looks a little weak, rework it"; reference TFA-24, the thrower's power tube): a tall
-- case of glossy keys that light one by one, PERFECT the big one on top, and for a marker a heavy stone the player's own
-- wings beat up the bar. The press has weight: everything stops for a moment, the key bursts into blocks, its light runs down
-- the case (FlightClient lets it into the pad), the word slams in. A miss: the wings fold and the stone drops.
--
-- Timing math shared with FlightClient / FlightServer (|offset| = seconds from the Green centre; the marker rises for
-- HALF_CYCLE s then falls, so marker t = 1 - |offset| / HALF_CYCLE):
--   Perfect |offset| <= 0.06 s  <=>  t >= 0.88 (Green)
--   Good    |offset| <= 0.16 s  <=>  0.68 <= t < 0.88 (Yellow 0.68-0.78, Lime 0.78-0.88)
--   Miss    otherwise           <=>  t < 0.68 (Orange 0.34-0.68, Red 0-0.34)
-- LaunchUI.BandAt(t) -> ("Red"|"Orange"|"Yellow"|"Lime"|"Green", bandIndex 1..5 bottom -> top, timing); FlightClient
-- sends that band NAME to the server. LaunchUI.TimingFor(offset) -> timing.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local ContextActionService = game:GetService("ContextActionService")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local Signal = require(Shared:WaitForChild("Signal"))
local WindowScene = require(script.Parent:WaitForChild("WindowScene"))
local State = require(script.Parent.Parent:WaitForChild("ClientState")) -- its sounds
local ZonesConfig = require(Config:WaitForChild("ZonesConfig"))

local LaunchUI = {}
LaunchUI.PowerChanged = Signal.new() -- (pct) the player moved the slider / MAX / DPad
LaunchUI.LaunchPressed = Signal.new() -- () LAUNCH button, or a click or tap off the buttons and the card
LaunchUI.Cancelled = Signal.new() -- () X button

LaunchUI.MIN_POWER = 0.10
LaunchUI.HALF_CYCLE = 0.5
LaunchUI.PERFECT_OFFSET = 0.06
LaunchUI.GOOD_OFFSET = 0.16
LaunchUI.BandEdges = { 0, 0.34, 0.68, 0.78, 0.88, 1.0 } -- band i spans [BandEdges[i], BandEdges[i + 1])
LaunchUI.BandNames = { "Red", "Orange", "Yellow", "Lime", "Green" }
LaunchUI.BandTiming = { "Miss", "Miss", "Good", "Good", "Perfect" }

local TIMING_MULT = { Perfect = 1.15, Good = 1.0, Miss = 0.8 }
do
	local ok, LuckMath = pcall(function()
		return require(Shared:WaitForChild("LuckMath"))
	end)
	if ok and type(LuckMath) == "table" and type(LuckMath.TIMING_MULT) == "table" then
		TIMING_MULT = LuckMath.TIMING_MULT
	end
end

local function bandIndex(t)
	t = math.clamp(tonumber(t) or 0, 0, 1)
	for i = 5, 2, -1 do
		if t >= LaunchUI.BandEdges[i] then
			return i
		end
	end
	return 1
end
LaunchUI.BandIndex = bandIndex

function LaunchUI.BandAt(t)
	local i = bandIndex(t)
	return LaunchUI.BandNames[i], i, LaunchUI.BandTiming[i]
end

function LaunchUI.TimingFor(offset)
	local a = math.abs(tonumber(offset) or math.huge)
	if a <= LaunchUI.PERFECT_OFFSET then
		return "Perfect"
	elseif a <= LaunchUI.GOOD_OFFSET then
		return "Good"
	end
	return "Miss"
end

function LaunchUI.MarkerFor(offset)
	return 1 - math.min(1, math.abs(tonumber(offset) or 1) / LaunchUI.HALF_CYCLE)
end

local CENTER = Vector2.new(0.5, 0.5)
local C = UITheme.Colors

-- "+15%" / "+0%" / "-20%" readouts per band, from LuckMath.TIMING_MULT
local READOUT_TEXT, READOUT_COLOR = {}, {}
for i = 1, 5 do
	local p = math.floor(((TIMING_MULT[LaunchUI.BandTiming[i]] or 1) - 1) * 100 + 0.5)
	READOUT_TEXT[i] = (if p >= 0 then "+" else "") .. tostring(p) .. "%"
	READOUT_COLOR[i] = C.Timing[i]
end

local gui = nil
local touch = false
local phase = "Hidden"
local power = 1.0
local markerT = -1
local lastBand = 0
local dragging = nil
local perfectStreak = 0 -- consecutive Perfect launches (from ShowResult); 2+ shows the FLAWLESS? prompt (GDD 6B)
-- Day 4 first launch: a player who has never flown gets LAUNCH, the timing bar and a tap hint; the power card (slider,
-- MAX, X, destination) waits for the second launch, when there is something to choose
local firstRun = false
local el = {} -- built instances
local show = nil -- the hit being played: { T0, Timing, Band, Y, Word }
local tapPulse = nil

-- card internals are laid out in card-height units (h = 1, w = ratio r) and stored as scale
local function cplace(gui_, r, x, y, w, h)
	gui_.Position = UDim2.fromScale(x / r, y)
	gui_.Size = UDim2.fromScale(w / r, h)
end

local updateVisibility

---------------------------------------------------------------------------------------------------- the launch bar
-- Measured in shares of its own height. Only the picture bends: the stone stands at t ^ BEND, so it starts slowly, shoots up, and
-- PERFECT is a fifth of the bar instead of an eighth. The bands' edges, names and timing are untouched.
local BEND = 1.7
local BAR = { Wide = 1.8, Case = 0.225, Key = 0.17, Crown = 0.31, Prize = 0.252, Rim = 0.03, Stone = 0.13, StoneW = 0.37, Wings = 0.78, Reach = 0.49 }
local STUDS, FAR, APART = 25, 48, 3.2 -- the wings' picture: studs to a bar's height, the lens's distance, each wing's root off the middle (behind the case's edge)
local HEX = Color3.fromHex
local KEYS = { -- bottom to top: light top, foot, edge
	{ HEX("#FF7D6B"), HEX("#EE2432"), HEX("#5C0410") },
	{ HEX("#FFBE52"), HEX("#FF7A10"), HEX("#702600") },
	{ HEX("#FFF483"), HEX("#FFC400"), HEX("#6E4300") },
	{ HEX("#DEFF6A"), HEX("#86E000"), HEX("#285400") },
	{ HEX("#86FFC6"), HEX("#00C968"), HEX("#003D26") },
}
local STEEL = { HEX("#6F80C4"), HEX("#26316F"), HEX("#080C26") }
local PEARL = { HEX("#FFFFFF"), HEX("#C3D0F0"), HEX("#0E163C") }
local WELL = HEX("#0A0E2A")
-- seconds after the press: everything stands still, the light runs down (FlightClient's PAD_LIGHT is their sum), the word flies
-- in, the bar drops out (after a miss only with the word: the stone falls first), the word goes, all is gone
local FREEZE, LIGHT, SLAM, DROP, STAY, GONE = 0.07, 0.21, 0.12, 0.44, 0.72, 0.92
local BITS = 26

local keys, bits = {}, {}
local wings = nil -- the player's own pair in a picture of its own (buildWings)
local barWide, barH, barAt = 1, 0.66, UDim2.fromScale(0.6, 0.42) -- widths and stone are a little larger on a phone (layout)
local wordSide = 1 -- the word flies in from the right (1) or the left
local link = nil
local B = { In = 0, Last = 0, Beat = 0, Fi = 12, Fo = 6, X = 0, Y = 0, VX = 0, VY = 0, Spark = 0 }

-- the middle of a piece, from the bar's middle line and its top, its size and its corner
local function put(f, x, y, w, h, r)
	f.Position, f.Size = UDim2.fromScale(0.5 + x * barWide / BAR.Wide, y), UDim2.fromScale(w * barWide / BAR.Wide, h)
	if r then
		local round = UDim.new(math.min(0.5, r * barWide / math.min(w * barWide, h)), 0)
		for _, c in f:GetDescendants() do
			if c:IsA("UICorner") then
				c.CornerRadius = round
			end
		end
	end
end
local function markY(t) -- the stone's middle
	local half = BAR.Rim + BAR.Stone * barWide / 2
	return 1 - half - t ^ BEND * (1 - 2 * half)
end

local function plate(parent, name, pal, z, share)
	local f = UITheme.frame(parent, { Name = name, ZIndex = z })
	UITheme.gradient(f, pal, 90).Color = UITheme.candySeq(pal)
	UITheme.corner(f, 0.2)
	UITheme.outline(f, { Dark = pal[3], LightAlpha = 0.6, Share = share or 0.004 })
	return f
end

local function buildBar()
	local bar = UITheme.cluster(gui, "Timing", nil, nil, 4)
	el.Timing = bar
	el.Heat = UITheme.glow(bar, UDim2.fromScale(0.5, 0.5), UDim2.fromScale(1, 1), C.White, 0, 1)
	if el.Heat then
		el.Heat:FindFirstChildOfClass("UIAspectRatioConstraint"):Destroy() -- as tall as the bar
	end
	local vf = Instance.new("ViewportFrame")
	vf.Name, vf.AnchorPoint, vf.BackgroundTransparency, vf.ZIndex = "Wings", CENTER, 1, 2
	vf.Ambient, vf.LightColor, vf.LightDirection = Color3.fromRGB(165, 168, 190), Color3.fromRGB(235, 235, 245), Vector3.new(-0.4, -1, -0.8)
	local cam = Instance.new("Camera")
	cam.FieldOfView, cam.CFrame = 2 * math.deg(math.atan(BAR.Wings * STUDS / 2 / FAR)), CFrame.new(0, 1, FAR)
	cam.Parent, vf.CurrentCamera, vf.Parent = vf, cam, bar
	el.Wings, wings = vf, nil
	el.Case, el.Crown = plate(bar, "Case", STEEL, 3, 0.0055), plate(bar, "Crown", UITheme.TSRButton.Gold, 5, 0.0055)
	for _, w in { { "Well", 4 }, { "CrownWell", 6 } } do
		el[w[1]] = UITheme.frame(bar, { Name = w[1], Color = WELL, ZIndex = w[2] })
		UITheme.corner(el[w[1]], 0.2)
	end
	for i, pal in KEYS do
		local f = plate(bar, "Key" .. i, pal, 7)
		UITheme.gloss(f, 0.4)
		UITheme.corner(UITheme.frame(f, { Name = "Shine", Color = C.White, Transparency = 0.55, Position = UDim2.fromScale(0.17, 0.5), Size = UDim2.fromScale(0.1, 0.7), ZIndex = 8 }), 0.5)
		local veil = UITheme.frame(f, { Name = "Veil", Color = C.White, ZIndex = 9 }) -- light in it: a little while the stone is above it, all white when the light passes
		UITheme.corner(veil, 0.2)
		keys[i] = { F = f, Veil = veil, Lit = 0, Flash = 0, Low = 0, High = 0 }
	end
	el.Light = UITheme.frame(bar, { Name = "Light", Color = C.White, ZIndex = 10, Visible = false })
	UITheme.corner(el.Light, 0.3)
	local fade = Instance.new("UIGradient")
	fade.Rotation, fade.Transparency = 90, NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.7, 0.15), NumberSequenceKeypoint.new(1, 0) })
	fade.Parent = el.Light
	el.MarkerGlow = UITheme.glow(bar, UDim2.fromScale(0.5, 0.5), UDim2.fromScale(1, 1), C.White, 0.7, 11)
	if el.MarkerGlow then
		el.MarkerGlow:FindFirstChildOfClass("UIAspectRatioConstraint"):Destroy() -- as wide as the stone
	end
	el.Marker = plate(bar, "Marker", PEARL, 12, 0.0065)
	UITheme.gloss(el.Marker, 0.5)
	el.Readout = UITheme.label(bar, { Name = "Readout", Text = "", ZIndex = 14, Stroke = 0.13, Glow = true }) -- its own piece: the stone is squeezed, the words are not
	for i = 1, BITS do
		local f = UITheme.frame(bar, { Name = "Bit", ZIndex = 16, Visible = false })
		UITheme.gradient(f, PEARL, 90)
		UITheme.corner(f, 0.22)
		UITheme.stroke(f, 0.12, WELL, Enum.ApplyStrokeMode.Border)
		bits[i] = { F = f, T = 0 }
	end
	lastBand = 0
end

local function layoutBar()
	local rim, prize = BAR.Rim, markY(LaunchUI.BandEdges[5])
	el.Timing.Size = UDim2.fromScale(BAR.Wide * barH, barH)
	put(el.Case, 0, (1 + prize) / 2, BAR.Case, 1 - prize, 0.05)
	put(el.Well, 0, (1 + prize) / 2, BAR.Key + 0.012, 1 - prize - 2 * rim + 0.02, 0.035)
	put(el.Crown, 0, (prize + rim) / 2, BAR.Crown, prize + rim, 0.05)
	put(el.CrownWell, 0, (prize + rim) / 2, BAR.Prize + 0.012, prize - rim + 0.012, 0.035)
	for i, k in keys do
		k.Low = if i == 1 then 1 - rim else markY(LaunchUI.BandEdges[i])
		k.High = if i == #keys then rim else markY(LaunchUI.BandEdges[i + 1])
		put(k.F, 0, (k.Low + k.High) / 2, if i == #keys then BAR.Prize else BAR.Key, k.Low - k.High - 0.009, 0.03)
	end
	put(el.Marker, 0, 0.5, BAR.StoneW, BAR.Stone * barWide, 0.035)
	put(el.Readout, 0, 0.5, BAR.StoneW * 0.94, BAR.Stone * barWide * 0.84)
	put(el.Wings, 0, 0.5, 2 * BAR.Reach, BAR.Wings * barWide)
	put(el.Light, 0, 0.5, BAR.Key, 0.2)
end

-- the pair he wears, in four pieces that turn on their joints: the root and the tip of either side
local function buildWings(tier)
	local m = require(script.Parent.Parent:WaitForChild("PetVisualController")).BuildWingModel(tier)
	-- every pair as wide as the next; at the widest part of the beat they reach 11.5 to 12.2 of the 12.25 studs their picture
	-- has to each side (measured for all twelve, 2026-12-23: a little larger, they were cut off straight at its edges)
	m:ScaleTo(m:GetScale() * 12.5 / math.max(1, m:GetExtentsSize().X))
	local home, w = m:FindFirstChild("Root").CFrame, { Tier = tier, Model = m }
	local parts = m:GetDescendants()
	for side = -1, 1, 2 do
		w[side] = { Inner = Instance.new("Model"), Outer = Instance.new("Model"), Joint = {} }
		w[side].Inner.Parent, w[side].Outer.Parent = m, m
	end
	for _, p in parts do
		if p:IsA("BasePart") and p.Name ~= "Root" then
			local at, on = home:ToObjectSpace(p.CFrame), p
			while on and not on:GetAttribute("Seg") do -- a glow, a turning ring: goes with the segment it sits on
				on = m:FindFirstChild(on:GetAttribute("JointParent") or "", true)
			end
			local half, seg = w[if at.X < 0 then -1 else 1], if on and on:GetAttribute("Seg") == "Outer" then "Outer" else "Inner"
			if p:GetAttribute("Kind") == "segment" then
				half.Joint[seg] = half.Joint[seg] or p:GetAttribute("Pivot") * m:GetScale()
			elseif math.abs(at.X) < 0.5 then
				p.Transparency = 1 -- the harness between them: the stone is there
			end
			p.Anchored, p.CFrame, p.Parent = true, at, half[seg]
		end
	end
	for side = -1, 1, 2 do
		local half = w[side]
		half.Root = half.Joint.Inner or Vector3.zero
		half.Tip = (half.Joint.Outer or half.Root) - half.Root
		half.Inner.WorldPivot, half.Outer.WorldPivot = CFrame.new(half.Root), CFrame.new(half.Root + half.Tip)
	end
	m.Parent = el.Wings
	return w
end
local function fitWings()
	local tier = tonumber(Players.LocalPlayer:GetAttribute("EquippedWingTier")) or 1
	if wings and wings.Tier == tier then
		return
	elseif wings then
		wings.Model:Destroy()
		wings = nil
	end
	local ok, w = pcall(buildWings, tier)
	if ok then
		wings = w
	else
		warn("[LaunchUI] the marker has no wings: " .. tostring(w)) -- the stone flies without them
	end
end

local function calm()
	return UITheme.Motion ~= nil and UITheme.Motion.reduced == true
end

local function kick(x, y)
	if not calm() then
		B.VX += x
		B.VY += y
	end
end

-- n blocks fly off the bar at height y, in a key's colours (nil = the stone's) with a white one between
local function throw(n, y, pal, speed)
	for i, b in bits do
		if n < 1 or calm() then
			return
		elseif b.T <= 0 then
			n -= 1
			local a, v = math.random() * 2 * math.pi, speed * (0.45 + 0.55 * math.random())
			b.X, b.Y, b.U, b.V = 0.09 * math.cos(a), y + 0.05 * math.sin(a), v * math.cos(a), v * math.sin(a) - 0.35 * speed
			b.S, b.T, b.W = (0.03 + 0.032 * math.random()) * math.max(1, speed / 1.5), 0.75, (math.random() - 0.5) * 1100
			local p = if pal and i % 4 ~= 0 then pal else PEARL
			b.F.UIGradient.Color, b.F.UIStroke.Color = UITheme.candySeq(p), p[3]
			b.F.Rotation = math.random(0, 90)
		end
	end
end

-- a fresh bar for a new aim
local function clearShow()
	show = nil
	el.Result.Visible, el.Light.Visible = false, false
	for _, k in keys do
		k.F.Visible, k.Lit, k.Flash = true, 0, 0
	end
	for _, b in bits do
		b.T = 0
	end
end

-- one frame of the hit: where the stone is, how it is squeezed, the wings' bend and the highest key that is lit
local function stepHit(now, dt)
	local h = show
	local age, key = now - h.T0 - FREEZE, keys[h.Band]
	if age < 0 then -- a few frames in which only the key's light changes
		key.Flash = 1
		return h.Y, 1.1, 0.8, B.Fi, B.Fo, h.Band
	elseif calm() then
		return h.Y, 1, 1, 14, 6, h.Band
	end
	local first = not h.Struck
	h.Struck = true
	if h.Timing == "Miss" then -- the wings fold up over him and he goes down like the stone he is
		h.V = (if first then -0.9 else h.V) + 14 * dt
		h.Y += h.V * dt
		if h.Y >= markY(0) then
			h.Y = markY(0)
			if h.V > 0.6 then
				h.Land = now
				throw(7, 0.97, nil, 0.9)
				kick(0, 0.35 * h.V)
				State.PlaySfx("BodyThud", { Volume = math.min(0.4, 0.12 * h.V), Pitch = 1.2 })
			end
			h.V = if h.V > 0.6 then -0.34 * h.V else 0
		end
		local lit = 1
		for i, k in keys do
			lit = if h.Y < k.Low then i else lit
		end
		local flat = if h.Land then math.exp(-11 * (now - h.Land)) else 0
		return h.Y, 1 + 0.25 * flat, 1 - 0.4 * flat, 74 + 9 * math.sin(now * 70), 40 + 14 * math.sin(now * 61), lit
	end
	local best = h.Timing == "Perfect"
	if first then -- the key bursts
		key.F.Visible = false
		for _, b in bits do
			b.T = 0
		end
		throw(if best then BITS else 14, (key.Low + key.High) / 2, KEYS[h.Band], if best then 2.1 else 1.5)
		kick(0, if best then -1.7 else -1)
		State.PlaySfx("RevealPop", { Volume = if best then 0.7 else 0.45, Pitch = 0.8 })
	end
	-- its light runs down the case and out at the foot, into the pad
	local u = math.min(age / LIGHT, 1)
	local y = key.Low + (1 - key.Low) * u ^ 1.6
	el.Light.Visible = u < 1
	el.Light.Position = UDim2.fromScale(0.5, y - 0.1)
	for i = 1, h.Band - 1 do
		if y >= keys[i].High and not h[i] then
			h[i] = true
			keys[i].Flash = 1
		end
	end
	if u >= 1 and not h.Down then
		h.Down = true
		kick(0, if best then 1.5 else 0.9)
		throw(6, 0.99, KEYS[h.Band], 1.1)
	end
	local squash = 0.16 * math.exp(-9 * age) * math.cos(34 * age)
	return h.Y, 1 + squash, 1 - squash, 42, 24, if u < 1 then h.Band else 0
end

-- the word flies in from the side, hits the bar and goes on the other way
local function stepWord(now)
	local age, x = now - show.T0 - FREEZE, 0
	if not calm() then
		local far = 0.7 * gui.AbsoluteSize.X / gui.AbsoluteSize.Y + 0.4
		if age < SLAM then
			x = far * (1 - math.max(0, age / SLAM) ^ 1.6)
		else
			if not show.Hit then
				show.Hit = true
				kick(-1.3 * wordSide, 0)
			end
			x = 0.03 * math.exp(-16 * (age - SLAM)) * math.sin(46 * (age - SLAM)) - far * math.clamp((age + FREEZE - STAY) / (GONE - STAY), 0, 1) ^ 2
		end
	end
	el.Result.Visible = age >= 0
	el.Result.Position = show.Word + UDim2.fromScale(wordSide * x * gui.AbsoluteSize.Y / gui.AbsoluteSize.X, 0)
end

local function stepBar(dt)
	local now, still = os.clock(), calm()
	if show and now - show.T0 > GONE then
		clearShow()
		updateVisibility()
		if not link then
			return
		end
	end
	dt = math.min(dt, 0.05)
	local t = math.max(markerT, 0)
	local y, sx, sy, fi, fo, lit = markY(t), 1, 1, 12, 6, bandIndex(t)
	local hot = math.clamp((t - 0.35) / 0.65, 0, 1) ^ 2
	if show then
		y, sx, sy, fi, fo, lit = stepHit(now, dt)
		hot = if show.Timing == "Miss" then 0 else hot * math.clamp(1.6 - 2 * (now - show.T0), 0, 1)
		stepWord(now)
	elseif not still then
		if t >= B.Last then -- up on hard strokes, down with the wings held up like a parachute
			B.Beat += dt * (26 + 14 * hot)
			fi, fo = 14 + 34 * math.sin(B.Beat), 4 + 26 * math.sin(B.Beat - 0.9)
		else
			fi, fo = 34, 14 + 6 * math.sin(now * 40)
		end
		if hot > 0.45 and now > B.Spark then -- it is hot up there
			B.Spark = now + 0.07
			throw(1, keys[#keys].High, KEYS[lit], 0.8 + 0.5 * hot)
		end
	end
	B.Last = t
	-- a blow throws the whole bar and it swings back; near the top it shakes
	local n = math.ceil(dt * 60)
	for _ = 1, n do
		B.VX -= (B.X * 900 + B.VX * 24) * dt / n
		B.VY -= (B.Y * 900 + B.VY * 24) * dt / n
		B.X += B.VX * dt / n
		B.Y += B.VY * dt / n
	end
	local shake = if still or show then 0 else hot
	local jx, jy = B.X + 0.0035 * shake * math.sin(now * 95), B.Y + 0.0025 * shake * math.sin(now * 113)
	-- everything comes in from outside the picture, a little too far and back; the bar drops out of it after the hit
	local v = if still then 0 else math.min((now - B.In) / 0.4, 1) - 1
	local off = -(2.2 * v ^ 3 + 1.2 * v ^ 2)
	el.LaunchInner.Position, el.CardBody.Position = UDim2.fromScale(0.5, 0.5 + 2.5 * off), UDim2.fromScale(0.5 - 1.3 * off, 0.5)
	jy += 1.2 * off + (if show and not still then 1.3 * math.clamp((now - show.T0 - (if show.Timing == "Miss" then STAY else DROP)) / (GONE - STAY), 0, 1) ^ 2 else 0)
	el.Timing.Position = barAt + UDim2.fromScale(jx * gui.AbsoluteSize.Y / gui.AbsoluteSize.X, jy)
	-- the stone and its wings
	put(el.Marker, 0, y, BAR.StoneW * sx, BAR.Stone * barWide * sy)
	el.Readout.Position, el.Wings.Position = UDim2.fromScale(0.5, y), UDim2.fromScale(0.5, y)
	-- the light round it and round the power card's knob breathes; near the top the stone's grows
	local breath = if still then 0 else 0.5 - 0.5 * math.cos(now * math.pi / 0.9)
	if el.MarkerGlow then
		put(el.MarkerGlow, 0, y, BAR.StoneW * (1.7 + 0.5 * hot), BAR.Stone * barWide * (2.6 + 1.2 * hot))
		el.MarkerGlow.ImageTransparency = (0.3 + 0.4 * breath) * (1 - 0.7 * hot)
	end
	if el.KnobGlow then
		el.KnobGlow.ImageTransparency = 0.25 + 0.45 * breath
	end
	local a = 1 - math.exp(-40 * dt)
	B.Fi += (fi - B.Fi) * a
	B.Fo += (fo - B.Fo) * a
	for side = -1, 1, 2 do
		local half = wings and wings[side]
		if half then
			local root = CFrame.new(half.Root + Vector3.xAxis * side * APART) * CFrame.Angles(0, side * 0.1, 0) * CFrame.Angles(0, 0, side * math.rad(B.Fi))
			half.Inner:PivotTo(root)
			half.Outer:PivotTo(root * CFrame.new(half.Tip) * CFrame.Angles(0, 0, side * math.rad(B.Fo)))
		end
	end
	-- the keys, the glow behind them and the light along the edges
	for i, k in keys do
		if i <= lit and k.Lit < 1 then
			k.Lit = 1
			k.Flash = math.max(k.Flash, if show then 0 else 0.45)
		elseif i > lit then
			k.Lit = math.max(0, k.Lit - 7 * dt)
		end
		k.Veil.BackgroundTransparency = 1 - math.max(0.9 * k.Flash, 0.16 * k.Lit)
		k.Flash = math.max(0, k.Flash - 6 * dt)
	end
	local tone = KEYS[if show then show.Band else lit]
	if el.Heat then
		el.Heat.ImageColor3, el.Heat.ImageTransparency = tone[2], 0.75 - 0.65 * hot
		put(el.Heat, 0, 0.5 - 0.12 * hot, 0.8 + 0.35 * hot, 1.2 + 0.15 * hot)
	end
	for _, f in { el.Case, el.Crown } do
		f.OutlineLight.Color, f.OutlineLight.Transparency = C.White:Lerp(tone[1], 0.6 * hot), 0.4 - 0.4 * hot
	end
	for _, b in bits do
		if b.T > 0 then
			b.T -= dt
			b.V += 3.4 * dt
			b.X += b.U * dt
			b.Y += b.V * dt
			b.F.Rotation += b.W * dt
			local k = b.S * math.clamp(b.T / 0.25, 0, 1)
			put(b.F, b.X, b.Y, k, k * barWide)
		end
		b.F.Visible = b.T > 0
	end
end

function updateVisibility()
	if not gui then
		return
	end
	local lp = Players.LocalPlayer
	gui.Enabled = not (lp and lp:GetAttribute("UIModalOpen") == true)
	el.Card.Visible = phase == "Aim" and not firstRun
	el.Launch.Visible = phase == "Aim"
	el.StepOff.Visible = phase == "Aim"
	el.Timing.Visible = phase == "Aim" or show ~= nil -- the hit is played out while the take-off film starts behind it
	el.Tap.Visible = phase == "Aim" and firstRun
	local on = gui.Enabled and el.Timing.Visible
	if on and not link then
		B.In = os.clock()
		fitWings()
		link = RunService.RenderStepped:Connect(stepBar)
		stepBar(0)
	elseif link and not on then
		link:Disconnect()
		link = nil
	end
end

local PAD_ACTION = "S5_LaunchPowerPad"
local PAD_KEYS = { Enum.KeyCode.DPadLeft, Enum.KeyCode.DPadRight, Enum.KeyCode.DPadDown, Enum.KeyCode.DPadUp, Enum.KeyCode.ButtonL1, Enum.KeyCode.ButtonR1 }
local PAD_DOWN = { [Enum.KeyCode.DPadLeft] = true, [Enum.KeyCode.DPadDown] = true, [Enum.KeyCode.ButtonL1] = true }
local function padAdjust(_, state, input)
	-- only while the power card is on screen (a modal disables the gui and keeps DPad for menu navigation)
	if state ~= Enum.UserInputState.Begin or phase ~= "Aim" or not (gui and gui.Enabled) then
		return Enum.ContextActionResult.Pass
	end
	local d = if PAD_DOWN[input.KeyCode] then -0.05 else 0.05
	local pct = math.clamp(math.floor((power + d) * 100 + 0.5) / 100, LaunchUI.MIN_POWER, 1)
	if pct ~= power then
		LaunchUI.SetPower(pct)
		LaunchUI.PowerChanged:Fire(pct)
	end
	return Enum.ContextActionResult.Sink
end

local function setFromX(x)
	local track = el.Track
	local a, s = track.AbsolutePosition.X, track.AbsoluteSize.X
	if s <= 0 then
		return
	end
	local frac = math.clamp((x - a) / s, 0, 1)
	local pct = math.floor((LaunchUI.MIN_POWER + (1 - LaunchUI.MIN_POWER) * frac) * 100 + 0.5) / 100
	if pct ~= power then
		LaunchUI.SetPower(pct)
		LaunchUI.PowerChanged:Fire(pct)
	end
end

-- card size in layout units (touch multiplies by M): wider on touch so MAX / X reach 46 px and the title still fits
local CARD = UITheme.POPUP

local builtTouch = nil -- input mode the elements were built for

local function build()
	touch = UserInputService.TouchEnabled
	builtTouch = touch
	local r = if touch then CARD.TouchW / CARD.TouchH else CARD.W / CARD.H -- card width / height
	el.Ratio = r

	-------------------------------------------------------------------------------------------------- power card
	local card = UITheme.cluster(gui, "PowerCard", Vector2.new(0, 1), "pinned bottom-left above the currencies (REF-174)", 5)
	el.Card = card
	-- Day 2 P8 (REF-185 chrome): glossy navy card with a thin glowing edge instead of the stud panel
	local body = UITheme.frame(card, { Name = "Body", ZIndex = 5 })
	body.BackgroundTransparency = 0.06
	UITheme.corner(body, 0.14)
	-- Day 13 (owner: the near-black popups looked dull): a purple body in the wing-card recipe with a lighter rim, and a
	-- saturated purple bar behind the top row (cyan and gold power text and the cyan fill read best on purple)
	local accent = UITheme.accent("HeaderPurple")
	UITheme.tint(body, accent, "Body", { Stroke = 0.012, Gloss = false, StarScale = 0.12 })
	WindowScene.Mount(body, "Wings", 0.14) -- the flight over the clouds it leads to
	WindowScene.Veil(body, UITheme.shade(accent, -0.45), 0.14, 90, { 0, 0.3, 1, 0.5 })
	UITheme.gloss(body, 0.08)
	el.CardBody = body

	-- top row, left to right: [wing icon] LAUNCH POWER  85%  [MAX] [X]  (card-height units; row >= 46 px on touch)
	local pad, row = 0.07, if touch then 0.305 else 0.24 -- 0.29 gave 43 px on a 780x360 phone
	local topY = pad + row / 2
	UITheme.header(body, "", "HeaderPurple", pad * 1.5 + row, 0.14) -- the bar ends above the track
	local iconS = row * 1.25
	local icon = UITheme.icon(body, "icon_wingpower", { Name = "Icon", ZIndex = 7 })
	cplace(icon, r, pad + iconS / 2, topY, iconS, iconS)
	local xl = pad + iconS + 0.03

	local xr = r - pad
	local xHolder = UITheme.frame(body, { Name = "CloseHolder", Transparency = 1, ZIndex = 8 })
	cplace(xHolder, r, xr - row / 2, topY, row, row)
	UITheme.closeX(xHolder, { Size = UDim2.fromScale(1, 1), ZIndex = 9, OnActivated = function()
		if phase == "Aim" then
			LaunchUI.Cancelled:Fire()
		end
	end })
	xr -= row + 0.04

	local maxW = row * 2
	local maxHolder = UITheme.frame(body, { Name = "MaxHolder", Transparency = 1, ZIndex = 8 })
	cplace(maxHolder, r, xr - maxW / 2, topY, maxW, row)
	UITheme.candyButton(maxHolder, { Name = "Max", Text = "MAX", Kind = "Gold", Size = UDim2.fromScale(1, 1), Corner = 0.3, Stroke = 0.08, TextStroke = 0.1, ZIndex = 9, OnActivated = function()
		if phase == "Aim" and power < 1 then
			LaunchUI.SetPower(1)
			LaunchUI.PowerChanged:Fire(1)
		end
	end })
	xr -= maxW + 0.04

	local span = xr - xl
	local titleW = span * 0.72
	local title = UITheme.label(body, { Name = "Title", Text = "LAUNCH POWER", XAlign = Enum.TextXAlignment.Left, ZIndex = 8, Stroke = 0.1 })
	cplace(title, r, xl + titleW / 2, topY, titleW, row * 0.56)
	local valueW = span - titleW - 0.02
	local value = UITheme.label(body, { Name = "Value", Text = "100%", Color = C.Cyan, XAlign = Enum.TextXAlignment.Left, ZIndex = 8, Stroke = 0.1 })
	cplace(value, r, xr - valueW / 2, topY, valueW, row * 0.7)
	el.Value = value

	-- segmented track + knob
	local trackY, trackH = pad + row + 0.17, 0.15
	local track = UITheme.frame(body, { Name = "Track", Color = UITheme.shade(accent, -0.72), ZIndex = 7 })
	cplace(track, r, r / 2, trackY, r - 2 * (pad + 0.12), trackH)
	UITheme.corner(track, 0.5)
	UITheme.stroke(track, 0.16, nil, Enum.ApplyStrokeMode.Border)
	el.Track = track
	local fill = UITheme.frame(track, { Name = "Fill", Anchor = Vector2.new(0, 0.5), AnchorReason = "fill grows from the track's left end", Position = UDim2.fromScale(0, 0.5), Size = UDim2.fromScale(1, 1), ZIndex = 8 })
	UITheme.gradient(fill, UITheme.Gradients.Cyan, 90)
	UITheme.corner(fill, 0.5)
	local hl = UITheme.frame(fill, { Name = "Highlight", Color = C.White, Transparency = 0.5, Size = UDim2.fromScale(0.98, 0.38), Position = UDim2.fromScale(0.5, 0.26), ZIndex = 9 })
	UITheme.corner(hl, 0.5)
	local hg = Instance.new("UIGradient")
	hg.Rotation = 90
	hg.Transparency = NumberSequence.new(0.1, 1)
	hg.Parent = hl
	el.Fill = fill
	for i = 1, 9 do
		UITheme.frame(track, { Name = "Tick" .. i, Color = C.Black, Transparency = 0.45, Size = UDim2.fromScale(0.007, 0.62), Position = UDim2.fromScale(i / 10, 0.5), ZIndex = 9 })
	end
	local knob = UITheme.frame(track, { Name = "Knob", Color = C.White, Size = UDim2.fromScale(0.3, 2.05), Position = UDim2.fromScale(1, 0.5), ZIndex = 11 })
	UITheme.aspect(knob, 1)
	UITheme.corner(knob, 0.5)
	UITheme.stroke(knob, 0.1, nil, Enum.ApplyStrokeMode.Border)
	el.KnobGlow = UITheme.glow(knob, UDim2.fromScale(0.5, 0.5), UDim2.fromScale(2.3, 2.3), C.Cyan, 0.75, 10)
	local dot = UITheme.frame(knob, { Name = "Dot", Size = UDim2.fromScale(0.44, 0.44), ZIndex = 12 })
	UITheme.gradient(dot, UITheme.Gradients.Cyan, 90)
	UITheme.corner(dot, 0.5)
	el.Knob = knob

	local minL = UITheme.label(body, { Name = "Min", Text = "MIN", Color = C.White, XAlign = Enum.TextXAlignment.Left, ZIndex = 8, Stroke = 0.08 })
	cplace(minL, r, pad + 0.12 + 0.2, trackY + 0.165, 0.4, 0.09)
	local maxL = UITheme.label(body, { Name = "MaxText", Text = "MAX", Color = C.White, XAlign = Enum.TextXAlignment.Right, ZIndex = 8, Stroke = 0.08 })
	cplace(maxL, r, r - pad - 0.12 - 0.2, trackY + 0.165, 0.4, 0.09)

	-- drag area: covers the track row only (starts below the MAX / X row, so the buttons never overlap it)
	local hitTop = pad + row + 0.02
	local hitH = trackY + 0.17 - hitTop
	local hit = Instance.new("TextButton")
	hit.Name = "SliderHit"
	hit.AnchorPoint = CENTER
	hit.BackgroundTransparency = 1
	hit.Text = ""
	hit.AutoButtonColor = false
	hit.ZIndex = 13
	hit.Parent = body
	cplace(hit, r, r / 2, hitTop + hitH / 2, r - 2 * pad, hitH)
	hit.InputBegan:Connect(function(input)
		if phase ~= "Aim" then
			return
		end
		local t = input.UserInputType
		if t == Enum.UserInputType.MouseButton1 or t == Enum.UserInputType.Touch then
			dragging = input
			setFromX(input.Position.X)
		end
	end)

	local dest = UITheme.label(body, { Name = "Destination", Text = "Lands in: BREEZE VALLEY", XAlign = Enum.TextXAlignment.Left, ZIndex = 8, Stroke = 0.09 })
	dest.RichText = true
	cplace(dest, r, r / 2, 1 - pad - 0.075, r - 2 * pad, 0.14)
	el.Dest = dest
	-- "FLAWLESS?" gold sticker on the destination row (2+ Perfects in a row); the destination text gives it room
	local fw = 0.95
	local flawless = UITheme.frame(body, { Name = "FlawlessHolder", Transparency = 1, ZIndex = 9, Visible = false })
	cplace(flawless, r, r - pad - fw / 2, 1 - pad - 0.075, fw, 0.19)
	flawless.Rotation = -5
	el.Flawless = flawless
	el.FlawlessPill = UITheme.pill(flawless, { Name = "Flawless", Kind = "Gold", Text = "FLAWLESS?", Size = UDim2.fromScale(1, 1), Corner = 0.5, Stroke = 0.1, ZIndex = 10, LabelSize = UDim2.fromScale(0.84, 0.72) })
	el.DestFull, el.DestShort = { r / 2, r - 2 * pad }, { pad + (r - 2 * pad - fw - 0.04) / 2, r - 2 * pad - fw - 0.04 }

	-------------------------------------------------------------------------------------------------- LAUNCH button
	local launch = UITheme.cluster(gui, "LaunchHolder", Vector2.new(0.5, 1), "pinned to the bottom centre, clear of thumbstick and jump", 5)
	el.Launch = launch
	local inner = UITheme.frame(launch, { Name = "Inner", Transparency = 1, ZIndex = 5 })
	el.LaunchInner = inner
	local launchBtn = UITheme.candyButton(inner, { Name = "Launch", Text = "LAUNCH!", Kind = "Lime", Size = UDim2.fromScale(1, 1), Corner = 0.3, Stroke = 0.07, TextStroke = 0.11, ZIndex = 6, OnActivated = function()
		if phase == "Aim" then
			LaunchUI.LaunchPressed:Fire()
		end
	end })
	UITheme.shine(launchBtn, { Every = 2.2 }) -- Day 5: the one button that starts a run catches a highlight now and then

	-- Day 3 Launchpad scene: labelled Step Off (X / ButtonB) right of LAUNCH, clear of the thumbstick and jump zones
	local stepOff = UITheme.cluster(gui, "StepOffHolder", Vector2.new(0, 1), "pinned right of the LAUNCH button", 5)
	el.StepOff = stepOff
	UITheme.candyButton(stepOff, { Name = "StepOff", Text = if touch then "STEP OFF" else "STEP OFF (X)", Kind = "Red", Size = UDim2.fromScale(1, 1), Corner = 0.3, Stroke = 0.08, TextStroke = 0.1, ZIndex = 6, OnActivated = function()
		if phase == "Aim" then
			LaunchUI.Cancelled:Fire()
		end
	end })

	buildBar()

	local tap = UITheme.cluster(gui, "Tap", nil, nil, 6)
	el.Tap = tap
	el.TapLabel = UITheme.label(tap, { Name = "Text", Text = "TAP LAUNCH TO FLY!", Size = UDim2.fromScale(1, 1), ZIndex = 6, Stroke = 0.11, Glow = true })

	-------------------------------------------------------------------------------------------------- result pop
	local result = UITheme.cluster(gui, "Result", nil, nil, 12)
	result.Visible = false
	el.Result = result
	el.ResultText = UITheme.label(result, { Name = "Text", Text = "", Size = UDim2.fromScale(1, 0.68), Position = UDim2.fromScale(0.5, 0.34), ZIndex = 12, Stroke = 0.12, Glow = true })
	el.Streak = UITheme.label(result, { Name = "Streak", Text = "", Color = C.Gold, Size = UDim2.fromScale(0.7, 0.3), Position = UDim2.fromScale(0.5, 0.85), ZIndex = 12, Stroke = 0.12, Glow = true })
end

local function layout(mt)
	if mt.Touch ~= builtTouch then -- Studio device emulation flips TouchEnabled after Mount: rebuild for the new mode
		local destText = el.Dest and el.Dest.Text
		gui:ClearAllChildren()
		build()
		if destText then
			el.Dest.Text = destText
		end
		LaunchUI.SetPower(power)
		updateVisibility()
		if link then
			fitWings()
		end
	end
	touch = mt.Touch
	local k = if mt.Touch then mt.M else 1
	-- power card (the card's width / height ratio is fixed at build time; only the size changes here)
	local cw = (if touch then CARD.TouchW else CARD.W) * k
	local ch = cw / el.Ratio
	local maxW = 0.62 * mt.W / mt.H
	if cw > maxW then
		ch *= maxW / cw
		cw = maxW
	end
	local card = el.Card
	card.Size = UDim2.fromScale(cw, ch)
	if mt.Touch then
		card.AnchorPoint = Vector2.new(0, 0)
		card.Position = UDim2.fromScale(UITheme.ux(mt, 0.014), 0.03)
	else
		card.AnchorPoint = Vector2.new(0, 1)
		card.Position = UDim2.fromScale(UITheme.ux(mt, 0.016), 0.83)
	end
	-- LAUNCH button (bottom centre; on touch nudged right of the thumbstick zone, left of the jump button)
	local lw, lh = (if mt.Touch then 0.28 else 0.32) * k, (if mt.Touch then 0.095 else 0.1) * k
	el.Launch.Size = UDim2.fromScale(math.min(lw, 0.5 * mt.W / mt.H), lh)
	el.Launch.Position = UDim2.fromScale(if mt.Touch then 0.6 else 0.5, 0.975)
	local sw, sh = lh * 1.9, lh * (if mt.Touch then 0.8 else 0.62) -- touch: keep the tap target >= 44 px on phones
	local launchRight = (if mt.Touch then 0.6 else 0.5) + math.min(lw, 0.5 * mt.W / mt.H) * mt.H / mt.W / 2
	el.StepOff.Size = UDim2.fromScale(sw, sh)
	el.StepOff.Position = UDim2.fromScale(launchRight + 0.012, 0.975)
	-- the launch bar: from the top of the picture down to the buttons, or to the first-run hint over them. On a phone it may stand
	-- up into the empty strip beside Roblox's own buttons, and keeps clear of the power card (its wings pass behind that)
	local s = if mt.Touch then mt.Soft else 1
	local tapY = 0.975 - lh - 0.012 - 0.05 * s
	local top = if mt.Touch then -0.1 else 0.09
	local foot = if mt.Touch and not firstRun then 0.975 - lh - 0.035 else tapY - 0.05 * s - 0.008
	barWide, barH = if mt.Touch then 1.25 else 1, foot - top
	barAt = UDim2.fromScale(if mt.Touch and not firstRun then math.max(0.6, UITheme.ux(mt, 0.034 + cw + BAR.StoneW * barWide * barH / 2)) else 0.6, (top + foot) / 2)
	wordSide = if mt.Touch then -1 else 1
	layoutBar()
	el.Tap.Size = UDim2.fromScale(math.min(0.75 * s, 0.9 * mt.W / mt.H), 0.1 * s)
	el.Tap.Position = UDim2.fromScale(if mt.Touch then 0.6 else 0.5, tapY)
	el.Result.Size = UDim2.fromScale(0.8 * s, 0.19 * s)
end

function LaunchUI.Mount(playerGui)
	if gui and gui.Parent then
		return gui
	end
	gui = UITheme.screenGui(playerGui, "LaunchUI", 20)
	gui:ClearAllChildren()
	build()
	UITheme.watchLayout(gui, layout)
	LaunchUI.SetPower(power)
	LaunchUI.SetMarker(0)
	local lp = Players.LocalPlayer
	if lp then
		lp:GetAttributeChangedSignal("UIModalOpen"):Connect(updateVisibility)
	end
	UserInputService.InputChanged:Connect(function(input)
		if not dragging then
			return
		end
		if input == dragging or (input.UserInputType == Enum.UserInputType.MouseMovement and dragging.UserInputType == Enum.UserInputType.MouseButton1) then
			setFromX(input.Position.X)
		end
	end)
	UserInputService.InputEnded:Connect(function(input)
		if dragging and (input == dragging or (input.UserInputType == Enum.UserInputType.MouseButton1 and dragging.UserInputType == Enum.UserInputType.MouseButton1)) then
			dragging = nil
		end
	end)
	-- Day 17 (owner: "if you click space, or leftclick it works aswell without hovering the button"): during Aim a
	-- click or tap anywhere fires LaunchPressed. Buttons (LAUNCH, STEP OFF, other guis) mark the input processed and
	-- keep it, so nothing fires twice; the power card's area (slider, MAX, X) never launches. FlightClient debounces.
	UserInputService.InputBegan:Connect(function(input, processed)
		local t = input.UserInputType
		if processed or phase ~= "Aim" or not gui.Enabled or (t ~= Enum.UserInputType.MouseButton1 and t ~= Enum.UserInputType.Touch) then
			return
		end
		local c = el.Card -- read here: a touch-mode rebuild replaces it
		if c and c.Visible then
			local a, s, p = c.AbsolutePosition, c.AbsoluteSize, input.Position
			if p.X >= a.X and p.X <= a.X + s.X and p.Y >= a.Y and p.Y <= a.Y + s.Y then
				return
			end
		end
		LaunchUI.LaunchPressed:Fire()
	end)
	updateVisibility()
	return gui
end

function LaunchUI.SetPhase(p)
	p = if p == "Aim" then p else "Hidden"
	local prev = phase
	phase = p
	dragging = nil
	if not gui then
		return
	end
	if p == "Aim" then
		ContextActionService:BindActionAtPriority(PAD_ACTION, padAdjust, false, Enum.ContextActionPriority.High.Value, table.unpack(PAD_KEYS))
	else
		ContextActionService:UnbindAction(PAD_ACTION)
	end
	if tapPulse then
		tapPulse:Cancel()
		tapPulse = nil
		el.TapLabel.Size = UDim2.fromScale(1, 1)
	end
	if p == "Aim" and prev ~= "Aim" then
		clearShow()
	end
	updateVisibility()
	-- FLAWLESS? prompt: sticker on the power card
	local flawless = perfectStreak >= 2
	if el.Flawless and el.Flawless.Visible ~= (flawless and p == "Aim") then
		el.Flawless.Visible = flawless and p == "Aim"
		local d = if el.Flawless.Visible then el.DestShort else el.DestFull
		el.Dest.Position = UDim2.fromScale(d[1] / el.Ratio, el.Dest.Position.Y.Scale)
		el.Dest.Size = UDim2.fromScale(d[2] / el.Ratio, el.Dest.Size.Y.Scale)
		if el.Flawless.Visible then
			UITheme.pop(el.FlawlessPill, 0.6, 0.3)
		end
	end
	if p == "Aim" and prev ~= "Aim" and firstRun then -- the hint breathes until the first tap
		task.delay(0.3, function()
			if phase == "Aim" and firstRun and not tapPulse and UITheme.pulse then
				tapPulse = UITheme.pulse(el.TapLabel, { period = 0.7, scale = 1.06 })
			end
		end)
	end
end

-- FlightClient, before SetPhase("Aim"): true while the player has never flown
function LaunchUI.SetFirstRun(on)
	firstRun = on == true
	if gui then
		layout(UITheme.metrics(gui)) -- the bar ends above the hint then
		updateVisibility()
	end
end

function LaunchUI.SetPower(pct)
	pct = math.clamp(tonumber(pct) or 1, LaunchUI.MIN_POWER, 1)
	if pct ~= pct then
		pct = 1
	end
	power = pct
	if not gui then
		return
	end
	local frac = (pct - LaunchUI.MIN_POWER) / (1 - LaunchUI.MIN_POWER)
	el.Knob.Position = UDim2.fromScale(frac, 0.5)
	el.Fill.Size = UDim2.fromScale(math.max(frac, 0.04), 1)
	el.Value.Text = string.format("%d%%", math.floor(pct * 100 + 0.5))
	el.Value.TextColor3 = if pct >= 0.995 then C.Gold else C.Cyan
end

function LaunchUI.SetDestination(zoneId, distanceS)
	if not gui then
		return
	end
	local z = ZonesConfig.Get(tonumber(zoneId) or 0) or ZonesConfig.Get(ZonesConfig.ZoneAt(tonumber(distanceS) or 0))
	if not z then
		return
	end
	local c = z.Colors.Accent
	local hexc = string.format("#%02X%02X%02X", math.floor(c.R * 255 + 0.5), math.floor(c.G * 255 + 0.5), math.floor(c.B * 255 + 0.5))
	el.Dest.Text = string.format('Lands in: <font color="%s">%s</font>', hexc, z.ShortName)
end

-- t: 0 = bottom .. 1 = top (called every frame by FlightClient: cheap, text only changes with the band)
function LaunchUI.SetMarker(t)
	t = math.clamp(tonumber(t) or 0, 0, 1)
	if math.abs(t - markerT) < 0.0015 then
		return
	end
	markerT = t
	if not gui then
		return
	end
	local band = bandIndex(t)
	if band ~= lastBand then
		lastBand = band
		el.Readout.Text = READOUT_TEXT[band]
		el.Readout.TextColor3 = READOUT_COLOR[band]
	end
end

-- "PERFECT!" (+ "xN STREAK!" from 2 in a row) | "GOOD!" + "TOO EARLY" / "TOO LATE" | "MISS!" + "TOO EARLY" / "TOO LATE".
-- signedOffset < 0 = stopped before the Green centre (GDD 6B signed feedback)
function LaunchUI.ShowResult(timing, signedOffset, streak)
	local n = tonumber(streak) or 0
	perfectStreak = if timing == "Perfect" then n else 0
	if not gui then
		return
	end
	local off = tonumber(signedOffset) or 0
	local text, color
	local sub, subColor = "", C.Gold
	if timing == "Perfect" then
		text, color = "PERFECT!", C.Timing[5]
		sub = if n >= 2 then string.format("x%d STREAK!", n) else ""
	elseif timing == "Good" then
		text, color = "GOOD!", C.Timing[4]
		sub, subColor = if off < 0 then "TOO EARLY" elseif off > 0 then "TOO LATE" else "", C.White
	else
		text, color = "MISS!", C.Timing[1]
		sub, subColor = if off < 0 then "TOO EARLY" else "TOO LATE", C.White
	end
	el.ResultText.Text = text
	el.ResultText.TextColor3 = color
	el.Streak.Text = sub
	el.Streak.TextColor3 = subColor
	-- the word lands on the bar just under the stone; after a miss over it, for the stone lies at the foot (stepBar plays the
	-- hit; it is gone before Cine/TakeoffFilm is at his face)
	local y = markY(math.max(markerT, 0))
	local wordY = if timing == "Miss" then 0.5 else math.min(y + 0.24, 0.66)
	show = { T0 = os.clock(), Timing = timing, Band = bandIndex(markerT), Y = y, Word = barAt + UDim2.fromScale(0, (wordY - 0.5) * barH) }
	updateVisibility()
end

function LaunchUI.GetPower()
	return power
end

function LaunchUI.GetPhase()
	return phase
end

return LaunchUI
