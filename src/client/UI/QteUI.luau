--!nocheck
-- QteUI (owner, 2026-12-22: "theres a QTE for that, also add QTEs somewhere else in the game if possible, they seem pretty
-- fun"): one big round button inside a ring, on the screen for a second or three. Its caller starts it and reads it.
--   local q = QteUI.Start({
--     Kind = "Mash"      press fast: every press fills more of the ring with gold
--          | "Ring",     a second ring closes in; press when it lies on the first, both are green for just that long
--     At = UDim2         its middle, or a function returning the world point it stays on; always kept on the screen
--     Seconds = 3.2      Mash: the longest it waits
--     Need = 10          Mash: presses that fill it. It drains slowly, and fills a little by itself
--     Beat = 0.9         Ring: seconds until the ring is there
--     OnTap = fn(value)  after every press that counts
--   })
--   q.Value 0..1    q.Done    q.Grade "Perfect" | "Good" | "Miss" once it is done    q:Stop()
-- Never a must: whoever does nothing ends with a quarter of the Value and gets everything else all the same.
-- It takes the presses itself (mouse, touch, E, Space, gamepad A), so none of them skips a film. While a film has the screen a
-- tap anywhere counts; while the thumbstick is there only one on the button does. It is gone by itself when a window opens over
-- it, when its player dies and when the next one starts.
-- Studio only: attribute QAQte = "Mash" | "Ring" | "stop" plays one, QAQteLast says how the last one went.
local ContentProvider = game:GetService("ContentProvider")
local ContextActionService = game:GetService("ContextActionService")
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme"))
local State = require(script.Parent.Parent:WaitForChild("ClientState"))
local RevealUI = require(script.Parent:WaitForChild("RevealUI"))

local QteUI = {}

local ACTION = "ConstellationQte"
local TAU = 2 * math.pi
local PERFECT, GOOD = 0.12, 0.28 -- seconds each side of the beat: an eight-year-old's hand is no closer than that
local DRAIN, ALONE = 0.07, 0.25 -- a second; and what it reaches with nobody there
local LEAVE = 0.24 -- how long it takes to go
local GRACE, LONGEST = 0.6, 2.5 -- a child goes on tapping after the last one: those are no skip either, until this long without one (or that long in all)
-- 2026-12-23 (owner: "Can you make it so that the button / QTE of the presents UI looks better? it looks a little clunky right
-- now"): one glossy button in one smooth ring, where twelve loose blocks stood round a button on a thick dark base. All sizes
-- are shares of the ring's outer width, and that is WIDE of the room the button has on the screen
local WIDE, FACE = 0.945, 0.712
local R, W = 0.445, 0.085 -- the ring: how far out its middle is, how wide it is
local BITS = 14 -- the most that fly at once
local rgb, WHITE = Color3.fromRGB, Color3.new(1, 1, 1)
local INK, TRACK = rgb(9, 11, 34), rgb(52, 42, 128)
local LIME, SKY = { rgb(178, 255, 58), rgb(62, 206, 24), rgb(20, 84, 6) }, { rgb(112, 214, 255), rgb(30, 132, 246), rgb(8, 44, 120) } -- top, foot, lip
local GOLD, PALE = { rgb(255, 232, 96), rgb(255, 158, 16) }, { WHITE, rgb(206, 222, 255) }
local WORDS = { Perfect = { "PERFECT!", 5 }, Good = { "GOOD!", 4 }, Miss = { "MISS!", 1 } } -- the launch's words and colours

local player = Players.LocalPlayer
local gui, holder, scale, body, lip, face, skin, hand, letter, word, catcher
local meter, closer, wave -- what fills, what closes in, what runs outward once it is done
local bits = {}
local run, conn, prompts = nil, nil, false

local function calm()
	return State.Settings.ReducedMotion == true
end

-- heard through a film's held breath too (AudioController's Hush)
local function sound(key, opts)
	opts = opts or {}
	opts.Over = true
	State.PlaySfx(key, opts)
end

local function alive()
	local h = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
	return h ~= nil and h.Health > 0
end

---------------------------------------------------------------------------------------------------------- the button
local function disc(parent, name, z, d, color, alpha)
	local f = UITheme.frame(parent, { Name = name, Size = UDim2.fromScale(d, d), Color = color, Transparency = 1 - (alpha or 1), ZIndex = z })
	UITheme.corner(f, 0.5)
	return f
end

local function blend(on, pal) -- from the top to the foot of it
	local g = Instance.new("UIGradient")
	g.Rotation, g.Color = 90, ColorSequence.new(pal[1], pal[2])
	g.Parent = on
	return g
end

-- a smooth line w wide along the edge of a disc d wide
local function line(f, d, w, color, alpha)
	local s = UITheme.stroke(f, w / d, color, Enum.ApplyStrokeMode.Border)
	s.BorderStrokePosition, s.Transparency = Enum.BorderStrokePosition.Center, 1 - (alpha or 1)
	return s
end

local function ring(parent, name, z, d, w, color, alpha)
	local f = disc(parent, name, z, d, WHITE, 0)
	return f, line(f, d, w, color, alpha)
end

-- A ring's two halves, each behind a window, with a cut through the ring's middle that turns with the value: the HUD draws its
-- timers' rings so. lit = what shows is the value's part, else it is the rest
local function halves(parent, z, d, w, color, alpha, lit)
	local out = { Lit = lit }
	for side = 1, 2 do -- right, left
		local win = UITheme.frame(parent, { Name = "Half", Transparency = 1, Size = UDim2.fromScale(0.5, 1), Position = UDim2.fromScale(side * -0.5 + 1.25, 0.5), ZIndex = z })
		win.ClipsDescendants = true
		local f, s = ring(win, "Ring", z, d, w, color, alpha)
		f.Position, f.Size = UDim2.fromScale(side - 1, 0.5), UDim2.fromScale(2 * d, d)
		local g = Instance.new("UIGradient")
		local a, b = 0, 1
		if (side == 1) ~= lit then
			a, b = 1, 0
		end
		g.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, a), NumberSequenceKeypoint.new(0.5, a), NumberSequenceKeypoint.new(0.501, b), NumberSequenceKeypoint.new(1, b) })
		g.Parent = s
		out[side] = { Win = win, Cut = g }
	end
	return out
end

local function turn(two, v)
	for side = 1, 2 do
		local n = math.clamp(2 * v - side + 1, 0, 1)
		two[side].Win.Visible = if two.Lit then n > 0 else n < 1
		two[side].Cut.Enabled, two[side].Cut.Rotation = n > 0 and n < 1, 180 * n -- a whole half needs no cut, so none shows as a seam
	end
end

local function build()
	if gui and gui.Parent then
		return
	end
	gui = UITheme.screenGui(player:WaitForChild("PlayerGui"), "QteUI", 54) -- over a film's words and its closing clouds (53)
	gui:ClearAllChildren()
	gui.Enabled = false
	holder = UITheme.cluster(gui, "Button")
	scale = Instance.new("UIScale")
	scale.Parent = holder
	body = UITheme.frame(holder, { Name = "Body", Transparency = 1 })
	local plate = disc(body, "Plate", 1, 1, INK)
	local shade = Instance.new("UIShadow")
	shade.Color, shade.Transparency, shade.Offset, shade.BlurRadius = INK, 0.57, UDim2.fromScale(0, 0.02), UDim.new(0.03, 0)
	shade.Parent = plate
	ring(body, "Track", 2, 2 * R, 1.04 * W, TRACK)
	-- gold all round, and over it as much of the track as is still empty: so its colours stand still while it fills. The track is
	-- a hair wider, else the gold shines through along its edges
	meter = { F = UITheme.frame(body, { Name = "Meter", Transparency = 1, ZIndex = 3 }), Caps = {} }
	local _, gold = ring(meter.F, "Gold", 1, 2 * R, 0.92 * W, WHITE)
	meter.Gold, meter.Rest = blend(gold, GOLD), halves(meter.F, 2, 2 * R, 1.04 * W, TRACK, 1, false)
	for i = 1, 2 do
		meter.Caps[i] = disc(meter.F, "End", 3, 0.92 * W, WHITE)
	end
	meter.Light = halves(meter.F, 4, 2 * R + 0.54 * W, 0.16 * W, WHITE, 0.59, true)
	-- the button: its face stands a hair above its lip and goes down on it
	lip = disc(body, "Lip", 4, 0.72, LIME[3])
	lip.Position = UDim2.fromScale(0.5, 0.512)
	face = disc(body, "Face", 5, FACE, WHITE)
	skin = blend(face, LIME)
	ring(face, "Rim", 1, 0.95, 0.02, WHITE, 0.47)
	local shine, glint = ring(face, "Shine", 1, 0.8, 0.075, WHITE)
	shine.Rotation = -44
	blend(glint, PALE).Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.31), NumberSequenceKeypoint.new(0.045, 0.31), NumberSequenceKeypoint.new(0.08, 1), NumberSequenceKeypoint.new(1, 1) })
	disc(face, "Dot", 1, 0.05, WHITE, 0.69).Position = UDim2.fromScale(0.444, 0.099)
	letter = UITheme.label(face, { Name = "Letter", Text = "E", Glow = true, Size = UDim2.fromScale(0.62, 0.62), Position = UDim2.fromScale(0.5, UITheme.LABEL_Y), ZIndex = 5, Stroke = 0.1 })
	-- its picture is asked for now, and until it is there the button is bare
	hand = Instance.new("ImageLabel")
	hand.Name, hand.AnchorPoint, hand.BackgroundTransparency, hand.ZIndex = "Hand", Vector2.new(0.5, 0.5), 1, 6
	hand.Size, hand.Image = UDim2.fromScale(0.47, 0.47), UITheme.image("qte_hand") or ""
	hand.Parent = body
	task.spawn(ContentProvider.PreloadAsync, ContentProvider, { hand })
	closer = {}
	closer.F, closer.Ink = ring(body, "Closing", 7, 2 * R, 1.42 * W, INK)
	closer.Band = line(closer.F, 2 * R, W, WHITE)
	closer.Band.ZIndex, closer.Blend = 2, blend(closer.Band, PALE)
	closer.LF, closer.Light = ring(body, "ClosingLight", 8, 2 * R + 0.54 * W, 0.16 * W, WHITE, 0.59)
	wave = {}
	wave.F, wave.Soft = ring(holder, "Wave", 0, 2 * R, 2 * W, WHITE, 0) -- it comes out from under the button
	wave.Core = line(wave.F, 2 * R, 0.9 * W, WHITE, 0)
	for i = 1, BITS do
		local f = UITheme.frame(holder, { Name = "Bit", Color = WHITE, ZIndex = 30, Visible = false })
		UITheme.corner(f, 0.32)
		UITheme.stroke(f, 0.13, INK, Enum.ApplyStrokeMode.Border)
		blend(f, if i % 3 == 0 then PALE else GOLD)
		bits[i] = { F = f, X = 0, Y = 0, U = 0, V = 0, S = 0, T = 0, W = 0 }
	end
	word = UITheme.label(gui, { Name = "Word", Text = "", Glow = true, ZIndex = 40, Stroke = 0.12 })
	word.Visible = false
	-- over everything here, and the only thing that is pressed
	catcher = Instance.new("TextButton")
	catcher.Name, catcher.Text, catcher.BackgroundTransparency, catcher.AutoButtonColor, catcher.Selectable = "Catcher", "", 1, false, false
	catcher.AnchorPoint, catcher.ZIndex = Vector2.new(0.5, 0.5), 100
	catcher.Parent = gui
	catcher.InputBegan:Connect(function(io)
		if io.UserInputState == Enum.UserInputState.Begin and (io.UserInputType == Enum.UserInputType.MouseButton1 or io.UserInputType == Enum.UserInputType.Touch) then
			QteUI.Press()
		end
	end)
end

local function tone(g, pal, light) -- its own colours, or lit up
	g.Color = ColorSequence.new(pal[1]:Lerp(WHITE, light), pal[2]:Lerp(WHITE, light))
end

-- the colour a gradient has at t: the engine blends light, not numbers. For the ring's round ends, which have none
local function between(a, b, t)
	local function mix(x, y)
		return math.sqrt(x * x * (1 - t) + y * y * t)
	end
	return Color3.new(mix(a.R, b.R), mix(a.G, b.G), mix(a.B, b.B))
end

local function dress(pal)
	lip.BackgroundColor3 = pal[3]
	tone(skin, pal, 0)
end

-- a hand for a finger and a mouse, else the key or the pad's button
local function picture()
	local last = UserInputService:GetLastInputType()
	local pad, key = string.find(last.Name, "^Gamepad") ~= nil, last == Enum.UserInputType.Keyboard
	hand.Visible, letter.Visible = not (pad or key), pad or key
	letter.Text = if pad then "A" else "E"
end

local function burst(n, a, power) -- a few bits off the ring at angle a, or once all round it
	if calm() then
		return
	end
	local i = 0
	for _, b in bits do
		if i >= n then
			return
		elseif b.T <= 0 or not a then
			i += 1
			local w = if a then a + (math.random() - 0.5) * 0.9 else (i + 0.7 * math.random()) / n * TAU
			local v = (0.5 + math.random()) * (0.7 + 0.5 * power)
			b.X, b.Y, b.U, b.V = 0.5 + R * math.sin(w), 0.5 - R * math.cos(w), v * math.sin(w), -v * math.cos(w) - 0.5
			b.S, b.T, b.W = 0.05 + 0.035 * math.random(), 0.55, (math.random() - 0.5) * 900
			b.F.Rotation = math.random(0, 90)
		end
	end
end

---------------------------------------------------------------------------------------------------------- its presses
-- RevealUI hears a tap, Space and A all over the screen as "skip the film", so its skip is deaf meanwhile
local function guard(on)
	rawset(RevealUI.SkipPressed, "Fire", if on then function() end else nil)
	RevealUI.HoldSkip(on) -- its words crossed the ring, and a tap does not skip now
	if on and ProximityPromptService.Enabled then -- E is for the button: beside a station it opened that one's window over the film
		ProximityPromptService.Enabled, prompts = false, true
	elseif not on and prompts then
		ProximityPromptService.Enabled, prompts = true, false
	end
	if on then
		ContextActionService:BindActionAtPriority(ACTION, function(_, how)
			if how == Enum.UserInputState.Begin then
				QteUI.Press()
			end
			return Enum.ContextActionResult.Sink
		end, false, Enum.ContextActionPriority.High.Value + 100, Enum.KeyCode.E, Enum.KeyCode.Space, Enum.KeyCode.ButtonA)
	else
		ContextActionService:UnbindAction(ACTION)
	end
end

local function close()
	if conn then
		conn:Disconnect()
		conn = nil
	end
	run = nil
	guard(false)
	gui.Enabled = false
	word.Visible = false
	for _, b in bits do
		b.T, b.F.Visible = 0, false
	end
end

local function finish(q, grade)
	q.Done, q.Grade, q.ended = true, grade, os.clock()
	local full = grade ~= "Miss"
	if full then
		burst(BITS, nil, 1)
	end
	if q.Kind == "Ring" and (full or q.early) then -- no word for whoever did not try
		word.Text, word.TextColor3 = WORDS[grade][1], UITheme.Colors.Timing[WORDS[grade][2]]
		word.Visible = true
		sound("Timing" .. grade)
	elseif grade == "Perfect" then
		sound("TimingPerfect")
	end
	if RunService:IsStudio() then
		player:SetAttribute("QAQteLast", string.format("%s %s value=%.2f presses=%d after=%.2f", q.Kind, grade, q.Value, q.presses, q.ended - q.t0))
	end
end

function QteUI.Press()
	local q, now = run, os.clock()
	if q then
		q.heard = now
	end
	if not q or q.Done then
		return
	end
	q.presses += 1
	if q.Kind == "Ring" then
		local off = math.abs(now - q.t0 - q.Beat)
		q.down = 1
		if off > GOOD then -- too early: the button only wobbles, and there is still time
			q.early, q.kick = true, q.kick + 4
			picture()
			sound("UIClick")
			return
		end
		q.Value = if off <= PERFECT then 1 else 0.65
		q.kick += 9
		State.Signals.CameraShake:Fire(0.5 * q.Value, 0.2)
		finish(q, if off <= PERFECT then "Perfect" else "Good")
	else
		q.Value = math.min(1, q.Value + 1 / q.Need)
		q.down, q.hit = 1, now
		picture()
		q.kick += 5 + 6 * q.Value -- the last ones hit hardest
		burst(2 + math.floor(q.Value + 0.3), q.Value * TAU, q.Value)
		sound("RevealPop", { Volume = 0.6 + 0.6 * q.Value, Pitch = 0.85 + 0.95 * q.Value })
		State.Signals.CameraShake:Fire(0.1 + 0.4 * q.Value, 0.14)
		if q.Value >= 0.999 then
			finish(q, "Perfect")
		end
	end
	if q.OnTap then
		task.spawn(q.OnTap, q.Value)
	end
end

---------------------------------------------------------------------------------------------------------- every frame
-- its middle, in shares of the gui
local function where(q, mt, size)
	local x, y = 0.5, 0.7
	local cam = workspace.CurrentCamera
	if type(q.At) == "function" then
		local ok, p = pcall(q.At)
		local v = ok and typeof(p) == "Vector3" and cam and cam:WorldToScreenPoint(p)
		if v and v.Z > 0 then
			local at = (Vector2.new(v.X, v.Y) - gui.AbsolutePosition) / gui.AbsoluteSize
			x, y = at.X, at.Y
		end
	elseif typeof(q.At) == "UDim2" then
		x, y = q.At.X.Scale + q.At.X.Offset / mt.W, q.At.Y.Scale + q.At.Y.Offset / mt.H
	end
	local hx, hy = UITheme.ux(mt, size / 2) + 0.01, size / 2 + 0.02
	local stick = if mt.Touch and not q.wide then 0.36 else 0 -- the thumbstick's side, and the jump button's
	return math.clamp(x, math.max(hx, stick), math.min(1 - hx, 1 - 0.8 * stick)), math.clamp(y, hy, 1 - hy)
end

local function draw(q, now, dt)
	local mt = UITheme.metrics(gui)
	local size = math.min(if mt.Touch then math.max(0.36, 112 / mt.H) else 0.27, 0.6 * mt.Aspect) -- its button is never under 64 px wide
	local still, age = calm(), now - q.t0
	local gone = if q.Done then math.min((now - q.ended) / LEAVE, 1) else 0
	local won = q.Done and q.Grade ~= "Miss"
	-- a press throws the whole thing up and it swings back
	q.kick -= (q.jump * 900 + q.kick * 26) * dt
	q.jump += q.kick * dt
	q.down = math.max(0, q.down - dt / 0.13)
	local x, y = where(q, mt, size)
	local come = if still then 1 else math.min(age / 0.22, 1)
	local over = 1 + 2.7 * (come - 1) ^ 3 + 1.7 * (come - 1) ^ 2 -- up from below, a little too far and back
	local jump = if still then 0 else math.clamp(q.jump, -0.25, 0.25)
	holder.Position = UDim2.fromScale(x, y + size * (0.7 * (1 - over) - 0.15 * jump))
	holder.Size = UDim2.fromScale(WIDE * size, WIDE * size)
	catcher.Position = if q.wide then UDim2.fromScale(0.5, 0.5) else UDim2.fromScale(x, y)
	catcher.Size = if q.wide then UDim2.fromScale(1, 1) else UDim2.fromScale(UITheme.ux(mt, size * 1.2), size * 1.2)
	scale.Scale = 1 + 0.4 * jump
	local k = 1 - gone ^ 3
	body.Size = UDim2.fromScale(k, k)
	-- its face goes down with every press; between them the hand (or the key) shows how
	local beat = 0
	if not still and not q.Done then
		if q.Kind == "Ring" then
			beat = math.clamp(1 - math.abs(age - q.Beat) / 0.16, 0, 1)
		elseif now - q.hit > 0.4 then
			beat = math.max(0, math.sin(age * TAU * 3.2))
		end
	end
	local down = math.max(q.down, 0.8 * beat)
	face.Position = UDim2.fromScale(0.5, 0.488 + 0.024 * down - 0.05 * jump)
	face.Size = UDim2.fromScale(FACE - 0.02 * down, FACE - 0.02 * down)
	local lift = if still then 0 else 0.07 * (1 - math.max(q.down, beat))
	hand.Position, hand.Rotation = UDim2.fromScale(0.528 + 0.5 * lift, 0.535 + 0.024 * down + lift), 14 * lift / 0.07
	-- the ring: gold that fills it clockwise, or the one that closes in on it. A press lights it up
	local closing = q.Kind == "Ring"
	local light = if won then 1 - gone elseif q.presses > 0 then 0.6 * math.max(0, 1 - (now - q.hit) / 0.14) ^ 2 else 0 -- short: with fast presses it has to stay gold
	q.shown = if q.Value > 0.999 then 1 else q.shown + (q.Value - q.shown) * math.min(1, dt * 20)
	local v = if closing then 0 else q.shown
	meter.F.Visible = v > 0.005
	if meter.F.Visible then
		turn(meter.Rest, v)
		turn(meter.Light, if v < 1 then math.max(0, v - 0.006) else 1)
		tone(meter.Gold, GOLD, light)
		for i, c in meter.Caps do -- its round ends
			local a = if i == 1 then 0 else v * TAU
			c.Position = UDim2.fromScale(0.5 + R * math.sin(a), 0.5 - R * math.cos(a))
			c.BackgroundColor3 = between(GOLD[1], GOLD[2], 0.5 - 0.46 * math.cos(a)):Lerp(WHITE, light)
			c.Visible = v < 1
		end
	end
	closer.F.Visible, closer.LF.Visible = closing, closing
	if closing then
		if not q.Done then
			local off = math.abs(age - q.Beat)
			local band = if off <= PERFECT then LIME elseif off <= GOOD then GOLD else PALE
			if band ~= q.band then
				q.band = band
				dress(if band == PALE then SKY else LIME)
			end
			if q.ticks < 2 and age >= q.ticks * q.Beat / 2 then -- one, two, now
				q.ticks += 1
				sound("TimingTick", { Pitch = 1.1 + 0.25 * q.ticks })
			end
			local d = 2 * R * (1 + 1.47 * math.max(0, 1 - age / q.Beat))
			closer.F.Size, closer.LF.Size = UDim2.fromScale(d, d), UDim2.fromScale(d + 0.54 * W, d + 0.54 * W)
			closer.Ink.Thickness, closer.Band.Thickness, closer.Light.Thickness = 1.42 * W / d, W / d, 0.16 * W / (d + 0.54 * W)
			local clear = 1 - math.min(1, age / 0.12)
			closer.Ink.Transparency, closer.Band.Transparency, closer.Light.Transparency = clear, clear, 0.41 + 0.59 * clear
		end
		tone(closer.Blend, q.band, light)
	end
	-- done: one soft ring runs outward
	wave.F.Visible = won
	if won then
		local u = math.min((now - q.ended) / 0.4, 1)
		local d = 2 * R * (1 + 0.9 * (1 - (1 - u) ^ 2))
		wave.F.Size = UDim2.fromScale(d, d)
		wave.Soft.Thickness, wave.Core.Thickness = 2 * W / d, 0.9 * W / d
		wave.Soft.Transparency, wave.Core.Transparency = 1 - 0.4 * (1 - u) ^ 1.3, 1 - 0.8 * (1 - u) ^ 1.3
	end
	for _, b in bits do
		if b.T > 0 then
			b.T -= dt
			b.V += 3.6 * dt
			b.X += b.U * dt
			b.Y += b.V * dt
			local s = b.S * math.clamp(b.T / 0.25, 0, 1)
			b.F.Position, b.F.Size = UDim2.fromScale(b.X, b.Y), UDim2.fromScale(s, s)
			b.F.Rotation += b.W * dt
			b.F.Visible = b.T > 0
		end
	end
	word.Visible = word.Visible and now - q.ended < GRACE
	if word.Visible then
		local w = math.min((now - q.ended) / 0.2, 1)
		word.Size = UDim2.fromScale(UITheme.ux(mt, size * 1.7), size * 0.34)
		word.Position = UDim2.fromScale(x, y - size * (0.3 + 0.42 * (1 - (1 - w) ^ 3)))
	end
end

local function step(dt)
	local q = run
	if not q then
		return
	end
	local now = os.clock()
	if player:GetAttribute("UIModalOpen") == true or not alive() then
		q:Stop()
		return
	end
	local age = now - q.t0
	if not q.Done then
		if q.Kind == "Ring" then
			if age > q.Beat + GOOD then
				finish(q, "Miss")
			end
		else
			local left = if now - q.hit > 0.4 then DRAIN * dt else 0
			q.Value = math.max(q.Value - left, ALONE * math.min(age / q.Seconds, 1))
			if age >= q.Seconds then
				finish(q, if q.Value >= 0.5 then "Good" else "Miss")
			end
		end
	end
	draw(q, now, math.min(dt, 1 / 30)) -- the spring of a press flies apart over longer steps
	if q.Done and (now - math.max(q.ended, q.heard) >= GRACE or now - q.ended >= LONGEST) then
		close()
	end
end

---------------------------------------------------------------------------------------------------------- module
local Qte = {}
Qte.__index = Qte

-- gone at once, with whatever was reached
function Qte.Stop(self)
	if not self.Done then
		self.Done, self.Grade = true, "Miss"
	end
	if run == self then
		close()
	end
end

function QteUI.Start(o)
	build()
	if run then
		run:Stop()
	end
	local now = os.clock()
	local ring = o.Kind == "Ring"
	local q = setmetatable({
		Kind = if ring then "Ring" else "Mash", At = o.At, Seconds = o.Seconds or 3.2, Need = o.Need or 10, Beat = o.Beat or 0.9, OnTap = o.OnTap,
		Value = if ring then ALONE else 0, Done = false, Grade = nil,
		t0 = now, hit = now - 1, heard = 0, presses = 0, down = 0, jump = 0, kick = 0, ticks = 0, shown = 0, band = PALE,
		wide = not UserInputService.TouchEnabled or not GuiService.TouchControlsEnabled,
	}, Qte)
	run = q
	dress(if ring then SKY else LIME)
	picture()
	gui.Enabled = true
	guard(true)
	conn = RunService.RenderStepped:Connect(UITheme.wrap("QteUI", step))
	step(0)
	return q
end

task.defer(build) -- so its picture is there before the first one is needed

if RunService:IsStudio() then
	player:GetAttributeChangedSignal("QAQte"):Connect(function()
		local kind = player:GetAttribute("QAQte")
		if kind == "stop" and run then
			run:Stop()
		elseif kind == "Mash" or kind == "Ring" then
			QteUI.Start({ Kind = kind })
		end
	end)
end

return QteUI
