--!nocheck
-- Cine/MomentsFilm (2026-12-21, docs/FILM_PLAN.md): the flight's short moments, felt in the air, the light, the picture and the ear.
-- They play many times a minute, so everything is built once, a moment costs a few dozen particles, nothing runs between two of
-- them, and the middle of the picture, where the way is, stays free.
--   Ring()            through a star ring: vapour is thrown off all round him and the air tears off behind, his wings light up
--   Gold()            FlightServer has paid a ring. Every fourth, which is the one that fills the dash, rings like a bell: a light
--                     races ahead of him down the way, sparks where it goes by, and he plays for joy (Spin, FlightClient's body):
--                     once round, head over heels, or a wave with both wings, by turns
--   Dash(seconds, clear)   he tucks in and tears a tunnel into the air for as long as the dash lasts. A flight's first TRICKS
--                     dashes have a second beat (owner, 2026-12-22: "also add QTEs somewhere else in the game if possible, they seem
--                     pretty fun"): UI/QteUI's ring closes beside him, and a press on it is a trick, nothing more. clear = no storm
--                     cloud that costs him anything is near his way
--   Storm(seconds) -> way   a storm cloud: two strokes of lightning, the edges of the picture go dark, and which way it throws him
--                     about (TUMBLES, by turns; QAFilmWay = 1 to 3 picks one for a test); Roll(u, side) = how far the tumble's
--                     camera (FlightClient.tumbleView) rolls against him
--   stamina under LOW: the edges close in with his heart and his breath, faster and tighter, until a ring helps or he falls
-- FlightClient calls them. Reduced Motion keeps the sounds, the light and a still, faint edge.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local FlightFilm = require(script.Parent:WaitForChild("FlightFilm"))
local Client = script.Parent.Parent
local FXKit = require(Client:WaitForChild("Flight"):WaitForChild("FXKit"))
local Impact = require(Client:WaitForChild("UI"):WaitForChild("Impact"))
local QteUI = require(Client.UI:WaitForChild("QteUI"))
local CorridorMath = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("CorridorMath"))

local MomentsFilm = {}

local LOW, WELL = 0.2, 0.26 -- share of the stamina the edges close in under, and let go over
local ROLL = math.rad(40)
local GOLDEN, REST, JOY = 4, 3, 0.7 -- one ring in GOLDEN, REST s apart at least (at full speed he takes five a second); the roll's seconds
local TRICKS = 2
local RACE, FAR = 0.75, 430 -- seconds the light races ahead for, and the studs it gets ahead of him
local WHITE = Color3.new(1, 1, 1)
local GOLD, CYAN = Color3.fromRGB(255, 205, 70), Color3.fromRGB(90, 225, 255)
local AMBER, AZURE = Color3.fromRGB(255, 170, 20), Color3.fromRGB(30, 160, 255) -- gold and air that still show against white clouds
local STORM, BLOOD, DEEP = Color3.fromRGB(26, 16, 58), Color3.fromRGB(120, 6, 34), Color3.fromRGB(6, 34, 104)
local V, ANG = Vector3.new, CFrame.Angles
local BACK = CFrame.Angles(math.rad(90), 0, 0) -- a burst's Top turned back along the way: its rings lie across it

local State = nil
local fx = nil -- the bursts, built at the first run
local lamp = nil -- the light on him
local lampAt, lampFor, lampOf, lampFlicker = 0, 0.01, 0, false
local cone = 0 -- until when the cone goes with him
local dashAt, dashEnd, tunnelAt = 0, 0, 0
local chain, ringAt = 0, -10
local paid, goldAt = 0, -10
local spinAt, spinFor, spinSide, turns, spinWay = -10, JOY, 1, 1, math.random(3)
local thrown = math.random(3) -- the last tumble's way
local tricks, beat = 0, nil -- the ring that is closing
local comet, sparkS = nil, 0 -- the light that races ahead { part, Trail, Light }; the corridor stud it throws its next sparks at
local stormAt, stormFor = -10, 1
local low, beatAt, breath = 0, 0, false -- low = 0..1, how far the edges have closed in
local gui, sides = nil, {}
local link = nil

local function calm()
	return State.Settings.ReducedMotion == true
end
local function smooth(u)
	u = math.clamp(u, 0, 1)
	return u * u * (3 - 2 * u)
end

-- Studio: attribute QAMoment names the last one and counts them (the capture tools read it)
local STUDIO, count = RunService:IsStudio(), 0
local function note(name)
	if STUDIO then
		count += 1
		Players.LocalPlayer:SetAttribute("QAMoment", name .. " " .. count)
	end
end

------------------------------------------------------------------------------------------------ built once

local function build()
	local T, R = FXKit.T, FXKit.recipe
	local line = T.line or T.wisp
	-- air torn off the rim of the burst's part, back along the way
	local function rim(n, speed, size, life, more)
		if not line then
			return nil
		end
		local spec = { tex = line, life = life, size = FXKit.seq(size, 0.25), alpha = FXKit.fade(0.3, 0.15, 0.5), speed = speed, spread = Vector2.new(5, 5), rot = NumberRange.new(90),
			orient = Enum.ParticleOrientation.VelocityParallel, shape = Enum.ParticleEmitterShape.Disc, style = Enum.ParticleEmitterShapeStyle.Volume, partial = 1 }
		for k, v in more or {} do
			spec[k] = v
		end
		return { n = n, tint = if spec.light then "flat" else "soft", flash = true, spec = spec }
	end
	local function with(layer) -- it goes on with him
		if layer then
			layer.spec.locked = true
		end
		return layer
	end
	local room = FlightFilm.Room()
	-- his own cloud, thrown off all round him; the middle stays clear
	local function vapour(n, speed, size)
		return with(FlightFilm.Drum(T.smoke or T.dust, n, speed, size, NumberRange.new(0.22, 0.4), FXKit.cs(WHITE), { book = if T.smoke then "once" else nil, alpha = FXKit.fade(0.62, 0.15, 0.4), light = 0.3, accel = Vector3.zero }))
	end
	local function sparks(tex, n, size, more) -- on the rim of the burst's part
		if not tex then
			return nil
		end
		local spec = { tex = tex, life = NumberRange.new(0.4, 0.7), size = FXKit.seq(size, 0.3), alpha = FXKit.fade(0, 0.2, 0.6), speed = NumberRange.new(1, 4), rot = NumberRange.new(0, 90), light = 0.35, influence = 0,
			shape = Enum.ParticleEmitterShape.Disc, style = Enum.ParticleEmitterShapeStyle.Volume, partial = 1 }
		for k, v in more or {} do
			spec[k] = v
		end
		return { n = n, tint = "flat", spec = spec }
	end
	local function burst(name, wide, ...)
		local b = FXKit.burst(room, name, FXKit.layers(...))
		b.part.Size = V(wide, 1, wide)
		return b
	end
	fx = {
		Cone = burst("MomentCone", 9, vapour(9, NumberRange.new(14, 24), { 1.2, 3, 4.4 }), rim(14, NumberRange.new(80, 150), { 1.2, 2.6, 0.4 }, NumberRange.new(0.16, 0.32))),
		Wave = burst("MomentWave", 40, sparks(T.star4, 5, { 0, 4.4, 0 }), sparks(T.twinkle, 6, { 0.6, 2.6, 0.3 }, { book = "loop" })),
		Coins = burst("MomentCoins", 2, with(R.stars(9, 14)), R.embers(8, 40)),
		-- its lines and its torn vapour are gone before they reach the lens; little glow, so that they stand out against white clouds too
		Tunnel = burst("MomentTunnel", 42, rim(18, NumberRange.new(150, 260), { 3, 6, 1.4 }, NumberRange.new(0.25, 0.42), { light = 0.25, influence = 0, alpha = FXKit.fade(0.1, 0.15, 0.4) }), T.smoke and { n = 6, tint = "soft", spec = { tex = T.smoke, book = "once", life = NumberRange.new(0.22, 0.3),
			size = FXKit.seq({ 3, 7, 9 }, 0.3), alpha = FXKit.fade(0.5, 0.25, 0.4), speed = NumberRange.new(150, 230), spread = Vector2.new(6, 6), rot = NumberRange.new(0, 360), light = 0.25, influence = 0.5,
			shape = Enum.ParticleEmitterShape.Disc, style = Enum.ParticleEmitterShapeStyle.Volume, partial = 1 } } or nil),
		Bolt = burst("MomentBolt", 5, with(T.lightning and { n = 5, spec = { tex = T.lightning, book = "random", fps = NumberRange.new(20, 30), life = NumberRange.new(0.16, 0.34), size = FXKit.seq({ 9, 13 }, 0.3), alpha = FXKit.seq({ 0, 0.2, 1 }),
			color = FXKit.cs(WHITE, Color3.fromRGB(150, 210, 255)), speed = NumberRange.new(1, 5), light = 1, influence = 0 } } or nil), R.embers(12, 46)),
	}
	comet = burst("MomentComet", 1, with(sparks(T.glow, 1, { 4, 15, 11 }, { life = NumberRange.new(RACE), speed = NumberRange.new(0), alpha = FXKit.fade(0, 0.02, 0.6) })), with(sparks(T.star4, 1, { 4, 13, 8 }, { life = NumberRange.new(RACE), speed = NumberRange.new(0), alpha = FXKit.fade(0, 0.02, 0.6), color = FXKit.cs(Color3.fromRGB(255, 250, 225)), spin = NumberRange.new(240) })))
	local a0, a1 = Instance.new("Attachment"), Instance.new("Attachment")
	a0.Position, a1.Position = V(0, 2.4, 0), V(0, -2.4, 0)
	a0.Parent, a1.Parent = comet.part, comet.part
	local tail = Instance.new("Trail")
	tail.Attachment0, tail.Attachment1, tail.Texture, tail.TextureMode = a0, a1, T.trail or "", Enum.TextureMode.Stretch
	tail.FaceCamera, tail.Enabled, tail.Lifetime, tail.LightEmission, tail.LightInfluence = true, false, 0.34, 0.3, 0
	tail.Color, tail.Transparency, tail.WidthScale = FXKit.cs(Color3.fromRGB(255, 236, 160), AMBER), FXKit.seqT({ 0, 0, 0.5, 0.25, 1, 1 }), NumberSequence.new(1, 0.1)
	tail.Parent = comet.part
	local glare = Instance.new("PointLight")
	glare.Color, glare.Range, glare.Brightness, glare.Shadows, glare.Parent = GOLD, 60, 0, false, comet.part
	comet.Trail, comet.Light = tail, glare
	-- a soft dark frame round the picture, under every other gui
	gui = Instance.new("ScreenGui")
	gui.Name = "FlightEdge"
	gui.ScreenInsets, gui.ResetOnSpawn, gui.DisplayOrder, gui.Enabled = Enum.ScreenInsets.None, false, -5, false
	for _, e in { { 0, 0, 0.3, 1, 0 }, { 1, 0, 0.3, 1, 180 }, { 0, 0, 1, 0.34, 90 }, { 0, 1, 1, 0.34, 270 } } do
		local f = Instance.new("Frame")
		f.Name = "Edge"
		f.AnchorPoint, f.Position, f.Size = Vector2.new(e[1], e[2]), UDim2.fromScale(e[1], e[2]), UDim2.fromScale(e[3], e[4])
		f.BorderSizePixel, f.BackgroundTransparency = 0, 1
		f:SetAttribute("AnchorReason", "a dark band along its own screen edge")
		local g = Instance.new("UIGradient")
		g.Rotation = e[5]
		g.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.35, 0.45), NumberSequenceKeypoint.new(0.7, 0.86), NumberSequenceKeypoint.new(1, 1) })
		g.Parent = f
		f.Parent = gui
		table.insert(sides, f)
	end
	gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
end

local function edge(a, color)
	gui.Enabled = a > 0.01
	for _, f in sides do
		f.BackgroundTransparency = 1 - a
		f.BackgroundColor3 = color
	end
end

local function light(color, brightness, seconds, flicker)
	local me = FlightFilm.Root()
	if not me then
		return
	end
	if not lamp or not lamp.Parent or lamp.Parent.Parent ~= me then
		local at = Instance.new("Attachment")
		at.Name, at.Position = "MomentLamp", V(0, 2.5, 3.5) -- behind him and over him: it lights what the camera sees
		lamp = Instance.new("PointLight")
		lamp.Shadows, lamp.Range, lamp.Parent = false, 22, at
		at.Parent = me
	end
	lamp.Color = color
	lampAt, lampFor, lampOf, lampFlicker = os.clock(), seconds, brightness, flicker == true
end

------------------------------------------------------------------------------------------------ while one of them runs

local function step(dt)
	local now, r, me = os.clock(), State.Run, FlightFilm.Root()
	local film = FlightFilm.Now()
	local busy = false
	if me and now < cone then
		busy = true
		fx.Cone.part.CFrame = CFrame.lookAt(me.Position, me.Position + CorridorMath.DIR, CorridorMath.UP) * BACK
		fx.Coins.part.CFrame = me.CFrame
		fx.Bolt.part.CFrame = me.CFrame
	end
	if lamp then
		local u = (now - lampAt) / lampFor
		local on = if u >= 1 then 0 elseif lampFlicker then (if (u * 5) % 2 < 1 then 1 - 0.4 * u else 0) else (1 - u) * (1 - u)
		lamp.Brightness = lampOf * on
		lamp.Enabled = on > 0
		busy = busy or u < 1
	end
	if comet.Trail.Enabled then
		busy = true
		local u = (now - goldAt) / RACE
		if u >= 1 or not r or film then
			comet.Trail.Enabled, comet.Light.Brightness = false, 0
		else -- from his own line to the middle of the way
			local s = r.S + 14 + FAR * u ^ 1.5
			local cf = CorridorMath.frameAt(s, r.Ox * (1 - u), r.Oy * (1 - u))
			comet.part.CFrame, comet.Light.Brightness = cf, 7 * math.min(1, u * 6) * (1 - u) -- it lights the way, not the wings it leaves behind
			if s >= sparkS then
				sparkS = s + 58
				FXKit.play(fx.Wave, cf * BACK, AMBER, 1, false, FXKit.Global)
			end
		end
	end
	if dashEnd > 0 then
		busy = true
		if not r or film then
			dashEnd = now
		elseif now >= tunnelAt then
			tunnelAt = now + 0.1
			FXKit.play(fx.Tunnel, CorridorMath.frameAt(r.S + math.max(60, r.MaxSpeed * 0.5), r.Ox, r.Oy) * BACK, AZURE, 1, false, FXKit.Global)
		end
		local left = dashEnd - now
		if left <= 0.05 then -- let go: the wings catch the air again
			dashEnd = 0
			if r and not film then
				FlightFilm.Lean(nil, 0)
				State.PlaySfx("WingFlapBig", { Volume = 0.5 })
				FXKit.play(fx.Cone, CorridorMath.frameAt(r.S, r.Ox, r.Oy) * BACK, WHITE, 1, calm(), FXKit.Global)
				cone = now + 0.34
			end
		else
			FlightFilm.Lean("skyShot", smooth(left / 0.25) * 0.85)
		end
	end
	if beat then
		if film or not r then
			beat:Stop()
		end
		busy = true
		beat = if beat.Done then nil else beat
	end
	-- the edges: the storm's dark over the heart's red
	local a, color = 0, BLOOD
	local share = if r and not film and State.FlightState == "Flying" then r.Stamina / math.max(0.01, r.StaminaMax) else 1
	local want = if share < LOW or (low > 0.05 and share < WELL) then 0.4 + 0.6 * math.clamp(1 - share / LOW, 0, 1) else 0
	low += (want - low) * (1 - math.exp(-dt * (if want > low then 5 else 3)))
	if low > 0.01 or want > 0 then
		busy = true
		local rate = 0.95 - 0.42 * low -- seconds from beat to beat
		if want > 0 and now - beatAt >= rate then
			beatAt = now
			note("low")
			breath = not breath
			State.PlaySfx("Heartbeat", { Volume = 0.5 + 0.5 * low })
			if breath then
				State.PlaySfx("BreathIn", { Volume = 0.3 + 0.3 * low, Pitch = 1.15 + 0.2 * low })
			end
			local cam = workspace.CurrentCamera
			if cam then
				State.Signals.FovPunch:Fire(cam.FieldOfView - 2 - 2.5 * low, 0.1) -- CameraController eases it back
			end
		end
		local x = now - beatAt
		local pulse = if calm() then 0.3 else math.exp(-x * 7) + 0.6 * (if x > 0.17 then math.exp(-(x - 0.17) * 7) else 0)
		a = low * (0.42 + 0.14 * low) + 0.3 * low * pulse
		if want > 0 and dashEnd == 0 then
			FlightFilm.Lean("sputter", 0.45 * low + 0.12 * low * pulse)
		elseif dashEnd == 0 and low < 0.05 and not film then
			FlightFilm.Lean(nil, 0)
		end
	end
	local s = 1 - (now - stormAt) / stormFor
	if s > 0 then
		busy = true
		local w = 0.8 * math.min(1, (now - stormAt) / 0.06) * s * s * (3 - 2 * s)
		if w > a then
			a, color = w, STORM
		end
	end
	if dashEnd > 0 and not calm() then
		local w = 0.55 * math.clamp((now - dashAt) / 0.08, 0, 1) * math.clamp((dashEnd - now) / 0.35, 0, 1)
		if w > a then
			a, color = w, DEEP
		end
	end
	edge(if film then 0 else a, color)
	if not busy then
		link:Disconnect()
		link = nil
		edge(0, BLOOD)
		if low > 0 then
			low = 0
		end
	end
end

local function go()
	if not fx or not fx.Cone.part.Parent then
		build()
	end
	link = link or RunService.RenderStepped:Connect(step)
end

local function burstHere(name, color, scale)
	local r, me = State.Run, FlightFilm.Root()
	if r and me then
		FXKit.play(fx[name], if name == "Cone" then CFrame.lookAt(me.Position, me.Position + CorridorMath.DIR, CorridorMath.UP) * BACK else me.CFrame, color, scale, calm(), FXKit.Global)
		cone = os.clock() + 0.4
	end
end

-- how a storm cloud throws him, by turns (Reduced Motion: the first, and the lens stays). Turn(e, side) = his body against the line
-- of flight, e = 0..1; Pose, Much = the pose and how much of it; Wings = theirs until he has them back; Eye(rel, w, side) = the lens
-- from him, out of its place behind him (rel) and back, w = 0..1..0; Tip = how much of ROLL the picture leans
local TUMBLES = {
	{ Pose = "fallGasp", Much = 0.6, Wings = "flare", Tip = 1, -- once round the line of flight, the lens swings out beside him
		Turn = function(e, side) return ANG(0, 0, side * 2 * math.pi * e) end,
		Eye = function(rel, w, side) return CFrame.fromAxisAngle(CorridorMath.UP, side * math.rad(75) * w) * rel end },
	{ Pose = "tumble", Much = 1, Wings = "freefall", Tip = 0, -- balled up, twice head over heels, the lens goes up over him
		Turn = function(e) return ANG(-4 * math.pi * e, 0, 0) end,
		Eye = function(rel, w) return CFrame.fromAxisAngle(CorridorMath.RIGHT, -math.rad(58) * w) * rel end },
	{ Pose = "flail", Much = 0.9, Wings = "flare", Tip = -0.6, -- whirled like a top, arms and legs flung out, the lens ducks away beside him and looks up
		Turn = function(e, side) return ANG(0, side * 4 * math.pi * e, 0) end,
		Eye = function(rel, w, side) return CFrame.fromAxisAngle(CorridorMath.UP, side * math.rad(50) * w) * CFrame.fromAxisAngle(CorridorMath.RIGHT, math.rad(36) * w) * rel end },
}

-- he plays, the way he leans already: way 1 right round, 2 head over heels, 3 a wave with both wings
local function play(seconds, n, way)
	spinAt, spinFor, turns, spinWay = os.clock(), seconds, n, way
	spinSide = if State.Tilt and State.Tilt.Roll > 0 then 1 else -1
end

------------------------------------------------------------------------------------------------ the moments

function MomentsFilm.Ring()
	if State.FilmAlone or FlightFilm.Now() then
		return
	end
	go()
	note("ring")
	local now = os.clock()
	local since = now - ringAt
	chain = if since < 2.5 then math.min(chain + 1, 5) else 1 -- ring after ring: whiter, brighter, higher
	ringAt = now
	burstHere("Cone", GOLD:Lerp(WHITE, 0.12 * chain), 1)
	if now - goldAt > 0.8 then
		light(GOLD, 1 + 0.25 * chain, 0.45)
	end
	if since > 0.35 then
		State.PlaySfx("WhooshBy", { Volume = 0.22 + 0.04 * chain, Pitch = 1.2 + 0.06 * chain })
	end
end

function MomentsFilm.Gold()
	local r, now = State.Run, os.clock()
	paid += 1
	if not r or paid < GOLDEN or now - goldAt < REST or FlightFilm.Now() then
		return
	end
	go()
	note("gold")
	paid, goldAt = 0, now
	if now - spinAt > spinFor then
		play(JOY, 1, spinWay % 3 + 1)
	end
	State.PlaySfx("BellToll", { Volume = 0.6, Pitch = 1.12, For = 2, FadeOut = 1.2 })
	State.PlaySfx("SparkleRise", { Volume = 0.35, For = 1, FadeOut = 0.5 })
	burstHere("Coins", GOLD, 1)
	light(GOLD, 2.4, 0.8)
	State.Signals.CameraShake:Fire(0.45, 0.25)
	if calm() then
		return
	end
	sparkS = r.S + 60
	comet.Trail:Clear()
	FXKit.play(comet, CorridorMath.frameAt(r.S + 14, r.Ox, r.Oy), AMBER, 1, false, FXKit.Global)
	comet.Trail.Enabled = true
end

-- a press on the ring's beat: once round, twice for a Perfect, through a hoop of light, and the wind he throws off goes with him
local function trick(value)
	local r = State.Run
	if not r then
		return
	end
	note("trick")
	play(if value >= 1 then 0.8 else 0.6, if value >= 1 then 2 else 1, spinWay % 2 + 1)
	burstHere("Cone", WHITE, 2.4)
	FXKit.play(fx.Wave, CorridorMath.frameAt(r.S + 0.25 * r.MaxSpeed, r.Ox, r.Oy) * BACK, CYAN, 3, false, FXKit.Global)
	light(CYAN:Lerp(WHITE, 0.5), 2.6, 0.7)
	Impact.Lines(1, WHITE)
	State.Boost = os.clock() + 1.6 -- his wings draw their light through it
	State.PlaySfx("WingFlapBig", { Volume = 0.6, Pitch = 1.2 })
	State.PlaySfx("WhooshBy", { Volume = 0.5, Pitch = 1.3 })
end

function MomentsFilm.Dash(seconds, clear)
	go()
	note("dash")
	burstHere("Cone", CYAN, 1.6)
	light(CYAN, 2, 0.7)
	Impact.Lines(1, CYAN)
	State.PlaySfx("HitSub", { Volume = 0.45 })
	State.PlaySfx("SpeedRush", { Volume = 0.9 })
	State.Boost = os.clock() + seconds - 0.4 -- WingMotion's trails stay lit as long as it lasts
	if calm() then
		return
	end
	State.Signals.CameraShake:Fire(0.35, seconds)
	dashAt, dashEnd, tunnelAt = os.clock(), os.clock() + seconds, 0
	if clear and tricks < TRICKS then
		tricks += 1
		beat = QteUI.Start({ Kind = "Ring", At = UDim2.fromScale(0.7, 0.62), Beat = 0.9, OnTap = trick })
	end
end

function MomentsFilm.Storm(seconds)
	go()
	note("storm")
	stormAt, stormFor = os.clock(), seconds + 0.2
	burstHere("Bolt", nil, 1)
	light(Color3.fromRGB(120, 185, 255), 2.2, 0.36, not calm()) -- blue and low, or white wings burn out
	FXKit.kick(0.6, 0.3, Color3.fromRGB(200, 225, 255))
	State.PlaySfx("HitThunder1", { Volume = 0.4, For = 1.4, FadeOut = 0.9 })
	State.PlaySfx("StormGust", { Volume = 0.7 })
	State.Signals.CameraShake:Fire(1.7, 0.45)
	if calm() then
		return TUMBLES[1]
	end
	thrown = RunService:IsStudio() and Players.LocalPlayer:GetAttribute("QAFilmWay") or thrown % #TUMBLES + 1
	return TUMBLES[thrown] or TUMBLES[1]
end

-- his play for joy or a trick, against the line of flight
function MomentsFilm.Spin(now)
	local u = (now - spinAt) / spinFor
	if u >= 1 or calm() then
		return CFrame.identity
	elseif spinWay == 3 then
		return ANG(0, 0, spinSide * math.rad(50) * math.sin(4 * math.pi * u) * (1 - u * u))
	end
	local a = turns * 2 * math.pi * smooth(u)
	return if spinWay == 2 then ANG(-a, 0, 0) else ANG(0, 0, spinSide * a)
end

-- the picture against the flyer: thrown over fast, slowly back. u = 0..1 of the tumble
function MomentsFilm.Roll(u, side)
	return -side * ROLL * math.sin(math.pi * math.clamp(u, 0, 1) ^ 0.62)
end

function MomentsFilm.Init(c)
	if State then
		return
	end
	State = c.State
	step = c.PerfStats.Wrap("MomentsFilm", step)
	State.Signals.RunStarted:Connect(function()
		if not fx then
			build()
		end
		chain, low, paid, tricks = 0, 0, 0, 0
	end)
	State.Signals.StaminaLow:Connect(go)
end

return MomentsFilm
