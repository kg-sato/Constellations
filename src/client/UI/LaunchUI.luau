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
-- The launch bar (owner, 2026-12-22: "looks a little weak", 2026-12-23: "looks low quality again, the wings dont look the best and
-- the UI doesnt really match"): the thrower's power tube (TFA-24), red at the foot to green on top, in the finish of our own
-- buttons; a glossy marker in the colour of its band rides it with the number beside it. The press has weight: everything stops for
-- a moment, bits fly off the marker, the tube flashes white from the top down (FlightClient lets that light into the pad), the word
-- slams in. After a miss the marker drops to the foot.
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
local SectionLook = require(script.Parent:WaitForChild("SectionCard")).LOOK
local ZonesConfig = require(Config:WaitForChild("ZonesConfig"))

local LaunchUI = {}
LaunchUI.PowerChanged = Signal.new() -- (pct) the player moved the slider / MAX / DPad
LaunchUI.LaunchPressed = Signal.new() -- () LAUNCH button, or a click or tap off the buttons and the card
LaunchUI.Cancelled = Signal.new() -- () X button
LaunchUI.AutoPressed = Signal.new() -- () the switch of the Auto-Launch pass

LaunchUI.MIN_POWER = 0.10
LaunchUI.HALF_CYCLE = 0.5
LaunchUI.PERFECT_OFFSET = 0.06
LaunchUI.GOOD_OFFSET = 0.16
LaunchUI.BandEdges = { 0, 0.34, 0.68, 0.78, 0.88, 1.0 } -- band i spans [BandEdges[i], BandEdges[i + 1])
LaunchUI.BandNames = { "Red", "Orange", "Yellow", "Lime", "Green" }
LaunchUI.BandTiming = { "Miss", "Miss", "Good", "Good", "Perfect" }

local TIMING_BONUS = { Perfect = 0.15, Good = 0.05, Miss = 0 }
do
	local ok, LuckMath = pcall(function()
		return require(Shared:WaitForChild("LuckMath"))
	end)
	if ok and type(LuckMath) == "table" and type(LuckMath.TIMING_BONUS) == "table" then
		TIMING_BONUS = LuckMath.TIMING_BONUS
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

-- "x1.15" / "x1.05" / "x1" readouts per band: the luck and money the launch adds (LuckMath.TIMING_BONUS)
local READOUT_TEXT = {}
for i = 1, 5 do
	READOUT_TEXT[i] = "x" .. 1 + (TIMING_BONUS[LaunchUI.BandTiming[i]] or 0)
end

local gui = nil
local touch = false
local phase = "Hidden"
local aimAt = 0 -- os.clock() when Aim began
local power = 1.0
local markerT = -1
local lastBand = 0
local dragging = nil
local perfectStreak = 0 -- consecutive Perfect launches (from ShowResult); 2+ shows the FLAWLESS? prompt (GDD 6B)
-- Day 4 first launch: a player who has never flown gets LAUNCH, the timing bar and a tap hint; the power card (slider,
-- MAX, X, destination) waits for the second launch, when there is something to choose
local firstRun = false
local el = {} -- built instances
local show = nil -- the hit being played: { T0, Timing, Band, Y }
local tapPulse = nil

-- card internals are laid out in card-height units (h = 1, w = ratio r) and stored as scale
local function cplace(gui_, r, x, y, w, h)
	gui_.Position = UDim2.fromScale(x / r, y)
	gui_.Size = UDim2.fromScale(w / r, h)
end

local updateVisibility
local auto = { Owned = false, On = false } -- the Auto-Launch pass (SetAuto)

local function calm()
	return UITheme.Motion ~= nil and UITheme.Motion.reduced == true
end

---------------------------------------------------------------------------------------------------- the sky behind the slider
-- 2026-12-23 (owner: "Have the launch power thing on the bottom left also display the animated background of each selected section
-- and have it change dynamically depending on which, make sure it doesnt reset the animation each time"): the section he would
-- land in moves behind the slider (WindowScene.Section). Each is made the first time it is wanted and only hidden afterwards, and
-- all run on the game's one clock, so none starts again. Two at most are seen at once, however fast he drags: the next one comes up
-- over the last, then the one he has reached by then; if he turns back on the way, it goes down again.
local SKY_IN = 0.22 -- s
local sky = {} -- [section] = its scene; Want, Under, Over = sections; K = how far the one on top has come up; Box, Veil, Dots

local function wantSky(id) -- its picture and the next two are fetched and stay there while the card shows: a dot each that is all but clear
	sky.Want = id
	for i = 1, math.min(id + 2, #SectionLook) do
		if sky.Box and not sky.Dots[i] then
			local dot = Instance.new("ImageLabel")
			dot.Name, dot.Image = "Dot" .. i, UITheme.image(string.format("zone_sky_%02d", i)) or ""
			dot.Size, dot.ImageTransparency, dot.BackgroundTransparency, dot.Parent = UDim2.fromScale(0.004, 0.004), 0.98, 1, sky.Box
			dot.Position = UDim2.fromScale(0.5, 0.5)
			sky.Dots[i] = dot
		end
	end
end

local DAY = { [1] = true, [2] = true, [11] = true, [15] = true, [16] = true } -- the light skies: a dark shade turned their sun and clouds grey
local function skyShade(id) -- the shade under the writing, in the section's own colour
	return if DAY[id] then UITheme.shade(SectionLook[id][1], -0.15) else UITheme.shade(SectionLook[id][2], -0.35)
end

local function hideSky(m) -- paused as well: a scene that is only hidden would still be moved every frame
	m.Frame.Visible = false
	m.Pause()
end

local function stepSky(dt)
	local want, under, over = sky.Want, sky[sky.Under], sky[sky.Over]
	if over and over.Built then
		local way = if want == sky.Over then 1 elseif want == sky.Under then -1 else 2.5 -- he has gone on already: quicker, so that it keeps up with a fast drag
		sky.K = math.clamp(sky.K + way * dt / SKY_IN, 0, 1)
		local k = sky.K * sky.K * (3 - 2 * sky.K)
		over.Frame.GroupTransparency = 1 - k
		for _, f in if calm() then {} else over.Steps do -- TierScene sees only a moment later that it is back: until then it is moved here
			f(os.clock())
		end
		sky.Veil.BackgroundColor3 = skyShade(sky.Under or sky.Over):Lerp(skyShade(sky.Over), k)
		if sky.K == 1 then
			if under then
				hideSky(under)
			end
			sky.Under, sky.Over = sky.Over, nil
		elseif sky.K == 0 then
			hideSky(over)
			sky.Over = nil
		end
	elseif not over and want and want ~= sky.Under and sky.Dots[want].IsLoaded then
		over = sky[want] or WindowScene.Section(sky.Box, want, 0.14, "Low")
		sky[want], sky.Over, sky.K = over, want, 0
		over.Frame.Visible, over.Frame.GroupTransparency, over.Frame.ZIndex = true, 1, 2
		over.Play()
		if under then
			under.Frame.ZIndex = 1
		end
	end
end

---------------------------------------------------------------------------------------------------- the launch bar
-- 2026-12-23 (owner: "looks low quality again, the wings dont look the best and the UI doesnt really match"): the thrower's tube
-- (TFA-24) with the edge of our own buttons. All sizes are shares of the tube's width.
-- Only the picture bends: the marker stands at t ^ BEND, so it starts slowly, shoots up, and PERFECT is a fifth of the tube
-- instead of an eighth. The bands' edges, names and timing are untouched.
local BEND, TALL = 1.7, 4.54 -- the tube's height in widths
-- how far from the tube's ends the marker's middle stops (owner, 2026-12-23: "has this outline of color for the moving part that
-- goes beyond the pill border"): the marker, its light and all of its colour stay inside the tube's border
local LAP = 0.2 / TALL
local RGB = Color3.fromRGB
local RUN = { { 0, RGB(40, 222, 110) }, { 0.14, RGB(74, 232, 96) }, { 0.28, RGB(190, 240, 58) }, { 0.44, RGB(255, 212, 48) }, { 0.64, RGB(255, 158, 48) }, { 0.84, RGB(255, 104, 78) }, { 1, RGB(255, 84, 92) } } -- top to foot
local ZONES = { RGB(255, 92, 88), RGB(255, 158, 48), RGB(255, 210, 48), RGB(176, 238, 60), RGB(60, 232, 104) } -- the marker in each band
local BLACK = Color3.new()
-- seconds after the press: everything stands still, the light runs down (FlightClient's PAD_LIGHT is their sum), the word flies
-- in, the bar leaves (after a miss a little later: the marker falls first), the word goes, all is gone
local FREEZE, LIGHT, SLAM, LEAVE, FELL, STAY, GONE = 0.07, 0.21, 0.12, 0.44, 0.56, 0.72, 0.92
local BITS = 8

local bits = {}
local barH, barAt, wordAt = 0.46, UDim2.fromScale(0.6, 0.41), UDim2.fromScale(0.6, 0.75) -- layout
local wordSide = 1 -- the word flies in from the right (1) or the left
local hop = 0 -- the bar rises this much of the picture for the word under it: on a phone the film's black bar would cover "Too Late"
local link = nil
local B = { In = 0, X = 0, Y = 0, VX = 0, VY = 0 }

-- a piece's middle: x from the tube's middle line, y from its top (0) to its foot (1)
local function put(f, x, y, w, h)
	f.Position, f.Size = UDim2.fromScale(0.5 + x, y), UDim2.fromScale(w, h / TALL)
	return f
end
local function level(u) -- 0 = as low as the marker goes .. 1 = as high
	return 1 - LAP - (1 - 2 * LAP) * u
end
local function markY(t)
	return level(t ^ BEND)
end
local function plus(c, n)
	return RGB(math.min(255, c.R * 255 + n), math.min(255, c.G * 255 + n), math.min(255, c.B * 255 + n))
end

local function paint(i) -- the marker, its light in the tube and the number in a band's colour (0 = the white of the blow)
	if B.Paint ~= i then
		B.Paint = i
		local c = ZONES[i] or C.White
		el.Marker.UIGradient.Color = ColorSequence.new(c:Lerp(C.White, 0.55), c:Lerp(BLACK, 0.06))
		el.Beam.BackgroundColor3 = plus(c, 60)
		if i > 0 then
			el.Readout.TextColor3 = plus(c, 40)
		end
	end
end

local function buildBar()
	local bar, edge = UITheme.cluster(gui, "Timing", nil, nil, 4), UITheme.Look.Edge -- as big as the tube
	el.Timing = bar
	local function piece(name, z, color, alpha, round)
		local f = UITheme.frame(bar, { Name = name, Color = color, Transparency = 1 - alpha, ZIndex = z })
		if round then
			UITheme.corner(f, round)
		end
		return f
	end
	local function light(f, color, clear) -- a soft light or shadow in a piece's own shape; layout sets how far it reaches
		local s = Instance.new("UIShadow")
		s.Color, s.Transparency, s.Parent = color, clear, f
		return s
	end
	local tube, run = piece("Tube", 3, C.White, 1, 0.27), {}
	for _, r in RUN do
		table.insert(run, ColorSequenceKeypoint.new(r[1], r[2]))
	end
	UITheme.gradient(tube, ZONES, 90).Color = ColorSequence.new(run)
	UITheme.outline(tube, { Dark = edge, LightAlpha = 0 }) -- the Launch! button's
	el.Shadow = light(tube, edge, 0.53)
	WindowScene.Veil(bar, RGB(60, 10, 60), 0.27, 0, { 0, 1, 0.55, 1, 0.78, 0.89, 1, 0.72 }).ZIndex = 4 -- its far side
	for i = 1, 5 do -- a line on every band's edge and one in the wide orange
		local at = if i == 5 then 0.34 else LaunchUI.BandEdges[i + 1] ^ BEND
		put(piece("LineLight", 5, C.White, 0.35), 0, level(at) + 0.0286 / TALL, 1, 0.025)
		put(piece("Line", 5, edge, 0.92), 0, level(at), 1, 0.032) -- the dark one last: on a small phone both fall on one row of pixels
	end
	put(piece("Streak", 6, C.White, 0.47, 0.5), -0.3, 0.4945, 0.14, TALL - 0.39)
	el.Rim = UITheme.stroke(put(piece("Rim", 7, C.White, 0, 0.26), 0, 0.5, 0.964, TALL - 0.036), 0.037, C.White, Enum.ApplyStrokeMode.Border)
	el.Rim.BorderStrokePosition = Enum.BorderStrokePosition.Inner
	el.Flash = WindowScene.Veil(bar, C.White, 0.27, 90, { 0, 1, 0.3, 0.45, 0.5, 0, 0.52, 1, 1, 1 }) -- a white front with a tail: stepHit runs it down the tube
	el.Flash.ZIndex, el.Flash.Visible = 8, false
	el.Beam = WindowScene.Veil(bar, C.White, 0.27, 90, { 0, 1, 0.38, 1, 0.46, 0.45, 0.54, 0.45, 0.62, 1, 1, 1 }) -- the marker lights the tube about it: a light in the tube's own shape, which stepBar slides along with it
	el.Beam.ZIndex = 9
	el.Marker = piece("Marker", 10, C.White, 1, 0.5)
	UITheme.gradient(el.Marker, ZONES, 90)
	UITheme.outline(el.Marker, { Dark = edge, LightAlpha = 0 })
	UITheme.corner(UITheme.frame(el.Marker, { Name = "Shine", Color = C.White, Transparency = 0.41, Position = UDim2.fromScale(0.5, 0.315), Size = UDim2.fromScale(0.86, 0.25), ZIndex = 11 }), 0.5)
	el.Readout = UITheme.label(bar, { Name = "Readout", Text = "", XAlign = Enum.TextXAlignment.Left, ZIndex = 12, Stroke = 0.13, Glow = true })
	for i = 1, BITS do
		local f = piece("Bit", 13, C.White, 1, 0.35)
		UITheme.gradient(f, ZONES, 90)
		UITheme.stroke(f, 0.14, edge, Enum.ApplyStrokeMode.Border)
		bits[i] = { F = f, T = 0 }
	end
	lastBand, B.Paint = 0, nil
end

local function kick(x, y)
	if not calm() then
		B.VX += x
		B.VY += y
	end
end

-- n glossy bits of the marker fly off both its ends
local function burst(n, y)
	for i = 1, n do
		local b, side = bits[i], if i % 2 == 0 then 1 else -1
		b.X, b.Y, b.U, b.V = side * (0.4 + 0.2 * math.random()), y, side * (1.4 + 2.8 * math.random()), -0.35 - 0.75 * math.random()
		b.S, b.T, b.W = 0.13 + 0.09 * math.random(), 0.36, (math.random() - 0.5) * 900
		b.F.UIGradient.Color, b.F.Rotation = el.Marker.UIGradient.Color, math.random(0, 90)
	end
end

-- a fresh bar for a new aim
local function clearShow()
	show = nil
	el.Result.Visible, el.Flash.Visible = false, false
	for _, b in bits do
		b.T = 0
	end
end

-- one frame of the hit: where the marker is, how it is squeezed and the band whose colour it has
local function stepHit(now, dt)
	local h = show
	local age = now - h.T0 - FREEZE
	if age < 0 then -- a few frames in which only the marker turns white
		return h.Y, 1.12, 0.75, if calm() then h.Band else 0
	elseif calm() then
		return h.Y, 1, 1, h.Band
	end
	local first = not h.Struck
	h.Struck = true
	if h.Timing == "Miss" then -- it loses its hold and drops to the foot
		h.V = (if first then -0.9 else h.V) + 14 * dt
		h.Y += h.V * dt
		if h.Y >= level(0) then
			h.Y = level(0)
			if h.V > 0.6 then
				h.Land = now
				burst(4, h.Y)
				kick(0, 0.35 * h.V)
				State.PlaySfx("BodyThud", { Volume = math.min(0.4, 0.12 * h.V), Pitch = 1.2 })
			end
			h.V = if h.V > 0.6 then -0.34 * h.V else 0
		end
		local flat = if h.Land then math.exp(-11 * (now - h.Land)) else 0
		return h.Y, 1 + 0.2 * flat, 1 - 0.45 * flat, math.min(h.Band, bandIndex(math.clamp((level(0) - h.Y) / (1 - 2 * LAP), 0, 1) ^ (1 / BEND)))
	end
	local best = h.Timing == "Perfect"
	if first then
		paint(h.Band)
		burst(if best then BITS else 6, h.Y)
		kick(0, if best then -1.7 else -1)
		State.PlaySfx("RevealPop", { Volume = if best then 0.7 else 0.45, Pitch = 0.8 })
	end
	-- the tube flashes white from the top down, and the light goes on into the pad
	local u = age / LIGHT
	el.Flash.Visible = u < 1.4
	el.Flash.UIGradient.Offset = Vector2.new(0, u ^ 1.3 - 0.5)
	if u >= 1 and not h.Down then
		h.Down = true
		kick(0, if best then 1.5 else 0.9)
	end
	local squash = 0.24 * math.exp(-9 * age) * math.cos(34 * age)
	return h.Y, 1 + squash, 1 - squash, h.Band
end

-- the word flies in from the side, stops hard under the bar and goes on the other way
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
	el.Result.Position = wordAt + UDim2.fromScale(wordSide * x * gui.AbsoluteSize.Y / gui.AbsoluteSize.X, 0)
end

local function stepBar(dt)
	local now, still = os.clock(), calm()
	stepSky(dt)
	if show and now - show.T0 > GONE then
		clearShow()
		updateVisibility()
		if not link then
			return
		end
	end
	dt = math.min(dt, 0.05)
	local t = math.max(markerT, 0)
	local y, sx, sy, band = markY(t), 1, 1, bandIndex(t)
	local hot = math.clamp((t - 0.35) / 0.65, 0, 1) ^ 2
	if show then
		y, sx, sy, band = stepHit(now, dt)
		hot = if show.Timing == "Miss" then 0 else hot * math.clamp(1.6 - 2 * (now - show.T0), 0, 1)
		stepWord(now)
	end
	paint(band)
	-- a blow throws the whole bar and it swings back; near the top it shakes
	local n, rest = math.ceil(dt * 60), if show and now - show.T0 > FREEZE then -hop else 0
	if still then
		B.Y = rest
	end
	for _ = 1, n do
		B.VX -= (B.X * 900 + B.VX * 24) * dt / n
		B.VY -= ((B.Y - rest) * 900 + B.VY * 24) * dt / n
		B.X += B.VX * dt / n
		B.Y += B.VY * dt / n
	end
	local shake = if still or show then 0 else hot
	local jx, jy = B.X + 0.0035 * shake * math.sin(now * 95), B.Y + 0.0025 * shake * math.sin(now * 113)
	-- everything comes in from outside the picture, a little too far and back; the bar goes up out of it after the hit
	local v = if still then 0 else math.min((now - B.In) / 0.4, 1) - 1
	local off = -(2.2 * v ^ 3 + 1.2 * v ^ 2)
	el.LaunchInner.Position, el.CardBody.Position = UDim2.fromScale(0.5, 0.5 + 2.5 * off), UDim2.fromScale(0.5 - 1.3 * off, 0.5)
	local leaving = if show then now - show.T0 - (if show.Timing == "Miss" then FELL else LEAVE) else 0
	jy += 1.2 * off - (if leaving <= 0 then 0 elseif still then 2 else 1.3 * math.min(1, leaving / (GONE - STAY)) ^ 2)
	el.Timing.Position = barAt + UDim2.fromScale(jx * gui.AbsoluteSize.Y / gui.AbsoluteSize.X, jy)
	put(el.Marker, 0, y, math.min(0.84 * sx, 0.9), 0.27 * sy)
	el.Beam.UIGradient.Offset = Vector2.new(0, y - 0.5)
	put(el.Readout, 2, if show or touch then math.min(y, 1 - 0.36 / TALL) else y, 2.4, 0.8) -- not into the word, or a phone's buttons
	-- near the top the tube's light line and the marker's light grow; the light round the power card's knob breathes
	el.Rim.Transparency, el.Beam.BackgroundTransparency = 0.49 - 0.4 * hot, 0.3 - 0.3 * hot
	if el.KnobGlow then
		el.KnobGlow.ImageTransparency = 0.25 + 0.45 * (if still then 0 else 0.5 - 0.5 * math.cos(now * math.pi / 0.9))
	end
	for _, b in bits do
		if b.T > 0 then
			b.T -= dt
			b.V += 3.4 * dt
			b.X += b.U * dt
			b.Y += b.V * dt
			b.F.Rotation += b.W * dt
			local k = b.S * math.clamp(b.T / 0.2, 0, 1)
			put(b.F, b.X, b.Y, k, k)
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
	el.Auto.Visible = phase == "Aim" and auto.Owned and not firstRun
	el.AutoFaces[1].Visible, el.AutoFaces[2].Visible = not auto.On, auto.On
	el.Timing.Visible = phase == "Aim" or show ~= nil -- the hit is played out while the take-off film starts behind it
	el.Tap.Visible = phase == "Aim" and firstRun
	local on = gui.Enabled and el.Timing.Visible
	if on and not link then
		B.In = os.clock()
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
	UITheme.gradient(body, { C.White, C.White }, 90).Color = UITheme.tintSeq(accent, "Body")
	sky = { Want = sky.Want, Dots = {}, Box = UITheme.frame(body, { Name = "Sky", Transparency = 1, ZIndex = 0 }) }
	sky.Veil = WindowScene.Veil(body, UITheme.shade(accent, -0.45), 0.14, 90, { 0, 0.55, 0.45, 0.76, 0.7, 0.6, 1, 0.36 })
	if sky.Want then
		wantSky(sky.Want)
	end
	UITheme.gloss(body, 0.08)
	el.CardBody = body

	-- top row, left to right: [wing icon] LAUNCH POWER  85%  [MAX] [X]  (card-height units; row >= 46 px on touch)
	local pad, row = 0.07, if touch then 0.305 else 0.24 -- 0.29 gave 43 px on a 780x360 phone
	local topY = pad + row / 2
	local head = UITheme.header(body, "", "HeaderPurple", pad * 1.5 + row, 0.14) -- the bar ends above the track
	-- 2026-12-23 (owner: "the UI doesnt really match"): the edge and the light line of the offer card, over the head or it would hide
	-- them; the card had a light violet line round it, and black lines twice as thick inside
	head.Rule.BackgroundColor3 = UITheme.Look.Edge
	local rim = UITheme.frame(body, { Name = "Edge", Transparency = 1, ZIndex = 7 })
	UITheme.corner(rim, 0.14)
	UITheme.outline(rim, { Dark = UITheme.Look.Edge, LightAlpha = UITheme.Look.Light })
	local iconS = row * 1.25
	local icon = UITheme.icon(body, "icon_speed", { Name = "Icon", ZIndex = 7 }) -- (the blue wing is Wing Power and nothing else, 2026-12-31)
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
	local title = UITheme.label(body, { Name = "Title", Text = "LAUNCH POWER", XAlign = Enum.TextXAlignment.Left, ZIndex = 8, Stroke = 0.1, Glow = true })
	cplace(title, r, xl + titleW / 2, topY, titleW, row * 0.56)
	local valueW = span - titleW - 0.02
	local value = UITheme.label(body, { Name = "Value", Text = "100%", Color = C.Cyan, XAlign = Enum.TextXAlignment.Left, ZIndex = 8, Stroke = 0.1, Glow = true })
	cplace(value, r, xr - valueW / 2, topY, valueW, row * 0.7)
	el.Value = value

	-- segmented track + knob
	local trackY, trackH = pad + row + 0.17, 0.15
	local track = UITheme.frame(body, { Name = "Track", Color = UITheme.shade(accent, -0.72), ZIndex = 7 })
	cplace(track, r, r / 2, trackY, r - 2 * (pad + 0.12), trackH)
	UITheme.corner(track, 0.5)
	UITheme.outline(track, { Dark = UITheme.Look.Edge, LightAlpha = 0 })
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
		UITheme.frame(track, { Name = "Tick" .. i, Color = UITheme.Look.Edge, Transparency = 0.45, Size = UDim2.fromScale(0.007, 0.62), Position = UDim2.fromScale(i / 10, 0.5), ZIndex = 9 })
	end
	local knob = UITheme.frame(track, { Name = "Knob", Color = C.White, Size = UDim2.fromScale(0.3, 2.05), Position = UDim2.fromScale(1, 0.5), ZIndex = 11 })
	UITheme.aspect(knob, 1)
	UITheme.corner(knob, 0.5)
	UITheme.outline(knob, { Dark = UITheme.Look.Edge, LightAlpha = 0 })
	el.KnobGlow = UITheme.glow(knob, UDim2.fromScale(0.5, 0.5), UDim2.fromScale(2.3, 2.3), C.Cyan, 0.75, 10)
	local dot = UITheme.frame(knob, { Name = "Dot", Size = UDim2.fromScale(0.44, 0.44), ZIndex = 12 })
	UITheme.gradient(dot, UITheme.Gradients.Cyan, 90)
	UITheme.corner(dot, 0.5)
	el.Knob = knob

	local minL = UITheme.label(body, { Name = "Min", Text = "MIN", Color = C.White, XAlign = Enum.TextXAlignment.Left, ZIndex = 8, Stroke = 0.08, Glow = true })
	cplace(minL, r, pad + 0.12 + 0.2, trackY + 0.2, 0.4, 0.09) -- clear of the knob
	local maxL = UITheme.label(body, { Name = "MaxText", Text = "MAX", Color = C.White, XAlign = Enum.TextXAlignment.Right, ZIndex = 8, Stroke = 0.08, Glow = true })
	cplace(maxL, r, r - pad - 0.12 - 0.2, trackY + 0.2, 0.4, 0.09) -- clear of the knob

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

	local dest = UITheme.label(body, { Name = "Destination", Text = "Lands in: BREEZE VALLEY", XAlign = Enum.TextXAlignment.Left, ZIndex = 8, Stroke = 0.09, Glow = true })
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

	-- 2026-12-25: the Auto-Launch pass's switch left of Launch, for who owns it (SetAuto)
	local autoH = UITheme.cluster(gui, "AutoHolder", Vector2.new(1, 1), "pinned left of the LAUNCH button", 5)
	autoH.Visible = false
	el.Auto, el.AutoFaces = autoH, {}
	for i, face in { { "AUTO: OFF", "Sky" }, { "AUTO: ON", "Lime" } } do
		el.AutoFaces[i] = UITheme.candyButton(autoH, { Name = if i == 1 then "Off" else "On", Text = face[1], Kind = face[2], Size = UDim2.fromScale(1, 1), Corner = 0.3, Stroke = 0.08, TextStroke = 0.1, ZIndex = 6, OnActivated = function()
			if phase == "Aim" then
				LaunchUI.AutoPressed:Fire()
			end
		end })
	end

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
	el.Auto.Size = el.StepOff.Size
	el.Auto.Position = UDim2.fromScale((if mt.Touch then 1.2 else 1) - launchRight - 0.012, 0.975) -- as far left of Launch as Step Off is right of it
	-- the launch bar: 0.46 of the picture as the thrower's, on a phone all the room between the top row and the buttons (or the
	-- first-run hint over them), right of the power card. The word slams in under it
	local s = if mt.Touch then mt.Soft else 1
	local tapY = 0.975 - lh - 0.012 - 0.05 * s
	local top = if mt.Touch then -0.02 else 0.065
	local foot = if mt.Touch and not firstRun then 0.975 - lh - 0.035 else tapY - 0.05 * s - 0.008
	barH = math.min(0.4625 * k, foot - top)
	barAt = UDim2.fromScale(if mt.Touch and not firstRun then math.max(0.6, UITheme.ux(mt, 0.028 + cw + 0.76 * barH / TALL)) else 0.6, (top + foot) / 2)
	hop = if mt.Touch then 0.085 else 0.02
	wordAt = barAt + UDim2.fromScale(0, barH / 2 - hop + 0.022 + 0.095 * s)
	wordSide = if mt.Touch then -1 else 1
	el.Timing.Size = UDim2.fromScale(barH / TALL, barH)
	local w = barH / TALL * mt.H
	el.Shadow.Offset, el.Shadow.BlurRadius = UDim2.fromOffset(0, 0.06 * w), UDim.new(0, 0.05 * w)
	el.Free = if mt.Touch then { 0.21, barAt.X.Scale - UITheme.ux(mt, barH / TALL / 2) - 0.015, 0.03 + ch + 0.015 } else nil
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
	-- keep it, so nothing fires twice; the first 0.4 s do not count, a thumb may still be turning the camera; the power card's area (slider, MAX, X) never launches. FlightClient debounces.
	UserInputService.InputBegan:Connect(function(input, processed)
		local t = input.UserInputType
		if processed or phase ~= "Aim" or os.clock() - aimAt < 0.4 or not gui.Enabled or (t ~= Enum.UserInputType.MouseButton1 and t ~= Enum.UserInputType.Touch) then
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
	if p == "Aim" and prev ~= "Aim" then
		aimAt = os.clock()
	end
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

-- FlightClient: whether he owns the Auto-Launch pass, and whether it is on
function LaunchUI.SetAuto(owned, on)
	auto.Owned, auto.On = owned == true, on == true
	updateVisibility()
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
	local h, sat = z.Colors.Accent:ToHSV()
	local c = Color3.fromHSV(h, math.min(sat, 0.5), 1) -- light enough to read on its own scene, as on the arrival pill
	local hexc = string.format("#%02X%02X%02X", math.floor(c.R * 255 + 0.5), math.floor(c.G * 255 + 0.5), math.floor(c.B * 255 + 0.5))
	el.Dest.Text = string.format('Lands in: <font color="%s">%s</font>', hexc, z.ShortName)
	wantSky(z.Id)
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
	-- stepBar plays the hit; it is gone before Cine/TakeoffFilm is at his face
	show = { T0 = os.clock(), Timing = timing, Band = bandIndex(markerT), Y = markY(math.max(markerT, 0)) }
	paint(show.Band)
	updateVisibility()
end

-- a phone's free strip under the power card, for the notices: { from, to, top } in gui scale
function LaunchUI.Free()
	return el.Free
end

function LaunchUI.GetPower()
	return power
end

function LaunchUI.GetPhase()
	return phase
end

return LaunchUI
