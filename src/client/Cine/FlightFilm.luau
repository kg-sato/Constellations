--!nocheck
-- Cine/FlightFilm (2026-12-21, docs/FILM_PLAN.md rows 8 to 11): the stage the flight's films share (TakeoffFilm, HorizonFilm,
-- OpeningFilm, HomecomingFilm). One film runs at a time. It takes the camera, the HUD, the thumbstick and, if it wants, the avatar's
-- pose, and it gives all of them back however it ends: played out, skipped by a tap, the avatar died, the run was aborted, an error.
--   FlightFilm.Init(ctx)               once (FlightClient)
--   FlightFilm.Run(name, args) -> film?     plays Cine/<name>.Play(args); a film that fails to start costs nothing but itself
--   FlightFilm.Load(name) -> module?   the film module itself
--   FlightFilm.Play(def) -> film?      what a film module calls. def.Name, def.Film (Film.new's table: Sfx, Shake and Calm are filled in) and
--     Mode = "Flight" | "Default"      the camera it hands back to
--     Step = fn(film, dt)              every frame after the clock moved, before the flyer and the camera do; dt runs twice as fast
--                                      with the player's faster films (Cine/FilmSpeed), as Body's does
--     Body = fn(film, dt, rig)         PreSimulation, after the Animator: poses the avatar (FlightClient's pose rests meanwhile)
--     Wait = { At = 2.4, Ready = fn }  the clock stands just before At until Ready() (the server's answer)
--     Skip = 3.4                       a tap jumps to this scene second (nil = it cannot be skipped)
--     Skipped = true                   it starts there: only its end is shown
--     SkipAfter = 0.5                  real seconds before a tap counts (1 when left out)
--     Free = 3.6                       from here the thumbstick is back (a finger down then already steers when the film ends)
--     Pace = fn(film) -> number        studs a scene second FlightClient flies the avatar at while the film runs
--     HoldsRun = true                  the server's LaunchConfirmed waits for the film's BeginRun()
--     Hold = true                      a hub film: keeps the camera and the hidden HUD even when another script hands them back
--     Still = true                     he cannot walk or jump while it plays
--     NoSigns = true                   the world's name signs are hidden
--     Brief = true                     a moment in the middle of the flight: no black bars and no button for faster films, and his thumb
--                                      stays on the stick (NoStick = true: it has none just now, as in the training)
--     Alone = true                     his own pet, which goes where he goes, and the plaza's drifting stars are out of the picture:
--                                      a lens close to him stood in the middle of them
--     Double = D                       a FlightDouble that acts in the film: posed with the film's clock, gone with the film
--     Done = fn(why)                   after everything is given back; why = "End" | "Died" | "Abort" | "Error" | ...
--   FlightFilm.Now() -> film?, def?    the running film (film.Skipped once a tap jumped it to its end)
--   FlightFilm.Stop(why)               ends it at once
--   FlightFilm.Flown() -> pace?, clock?     studs a scene second and the film clock's speed, or nil when the player flies
--   FlightFilm.HoldRun(fn, ...) -> boolean  a film with HoldsRun keeps the call for its own beat; false = call it now
--   FlightFilm.BeginRun() / Answered() that beat, and whether the call is there
--   FlightFilm.Lean(name?, w)          mixes BodyPose `name` into FlightClient's own pose by w (0..1)
--   FlightFilm.Path(points, times?) -> fn(u), length   a smooth way through world points, evenly fast along it for u = 0..1;
--                                      with times it is at each point at that second (u = seconds) and stands at both ends
--   FlightFilm.Chase(at?) -> eye, look the flight camera's own view right now (of him at `at`): a flight film ends on it, so the hand-over does not jump
--   FlightFilm.FaceToChase(clock, from, to, since) -> eye(), look()   the last shot of a flight film: at his face from `since`, the lens
--                                      stealing round him and closer, then from `from` round his right side to Chase() by `to`
--                                      (scene seconds of clock())
--   FlightFilm.SkipWanted()            a tap has asked for the end (it waits for the server's answer first)
--   FlightFilm.Light(values, seconds)  the film's own light: LightingFx.TweenTo's names, and Haze, Glare, Bloom
--   FlightFilm.Day(zone, seconds, exposure?, bloom?)   the section's own light again (0 = the hub's); a film that ends without it gets
--                                      it anyway. exposure = stops added to it, bloom instead of its own: then it is still the film's
--   FlightFilm.Sky(faces?)             another painted sky ({ Bk = image id, Dn, Ft, Lf, Rt, Up }) until Sky() or the film's end
--   FlightFilm.Lines(power, color)     UI/Impact's speed lines, inside the picture: under the film's black bars
--   FlightFilm.Cover(into, model) -> into / Hide(into, on)   collects a model's visible things into { Parts, Fx } and keeps them
--                                      out of sight while the film calls it with true
--   FlightFilm.Fx(name, layers) / Emit(name, cf, color?, scale?)   pooled FXKit bursts that slow down with the film
--   FlightFilm.Drum(tex, n, speed, size, life, color, more)   one FXKit layer thrown out flat all round from the rim of the burst's part
--   FlightFilm.GroundRing(name, wide, thin?)  the burst of a blow on grass: dust racing away from a rim `wide` studs
--                                      across; thin = the dust is gone again in a third of a second, streaks of torn air instead
--   FlightFilm.Quake(at, radii, size, height, lens?) -> go()   go() throws rings of the hub's own floor up round `at`, one after
--                                      the other; none right at the lens
--   FlightFilm.Prop(name, scale) -> Model?  a still clone out of ReplicatedStorage.Assets.CorridorProps
--   FlightFilm.Cloud(name, scale, cf, color) -> MeshPart?   a still piece of the fall film's clouds (CutsceneArt.FilmCloud) in Room()
--   FlightFilm.Bolt(at, color, wide?, down?, near?)   a branching strike of lightning, gone after a quarter of a second
--   FlightFilm.Lamp()                  this frame: a soft light on the avatar from the lens' side; gone with the film
--   FlightFilm.Behind(cf, to) -> 0..1  how far `to` lies behind his back: his wings stand there, and burn out close to a lamp
--   FlightFilm.Get(name)               another client module (ctx.Get)
-- A tap anywhere skips. While a film plays, LocalPlayer attribute FilmName names it and, in Studio, FilmLog holds the
-- real seconds of every shot of the last one (the capture tools read both). Studio only: attribute QAFilmSpeed slows a film to look at.
local ContentProvider = game:GetService("ContentProvider")
local GuiService = game:GetService("GuiService")
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local HttpService = game:GetService("HttpService")
local ProximityPromptService = game:GetService("ProximityPromptService")
local RunService = game:GetService("RunService")

local Film = require(script.Parent:WaitForChild("Film"))
local Client = script.Parent.Parent
local FilmSpeed = require(script.Parent:WaitForChild("FilmSpeed"))
local FXKit = require(Client:WaitForChild("Flight"):WaitForChild("FXKit"))
local BodyPose = require(Client:WaitForChild("Flight"):WaitForChild("BodyPose"))
local LightingFx = require(Client:WaitForChild("Flight"):WaitForChild("LightingFx"))
local RevealUI = require(Client:WaitForChild("UI"):WaitForChild("RevealUI"))
local Impact = require(Client:WaitForChild("UI"):WaitForChild("Impact"))
local Toasts = require(Client:WaitForChild("UI"):WaitForChild("Toasts"))
local CutsceneArt = require(Client:WaitForChild("Pets"):WaitForChild("CutsceneArt"))
local CorridorMath = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("CorridorMath"))
local ZonesConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("ZonesConfig"))

local FlightFilm = {}

local SKIP_AFTER = 1 -- real seconds
local SPARE = 6 -- real seconds over a film's own length before it is ended for it
local CHASE = { Back = 18, Up = 14, Ahead = 30 } -- CameraController's flight view as it starts (BACK, ABOVE, AHEAD)
FlightFilm.CHASE = CHASE

local player = Players.LocalPlayer
local ctx, State = nil, nil
local run = nil
local folder = nil
local bursts = {} -- name -> FXKit burst
local fxSpeed = 1
local STUDIO = RunService:IsStudio()

local function root()
	local char = player.Character
	local p = char and char:FindFirstChild("HumanoidRootPart")
	return if p and p:IsA("BasePart") then p else nil
end
FlightFilm.Root = root

function FlightFilm.Room()
	if not folder or not folder.Parent then
		folder = Instance.new("Folder")
		folder.Name = "ClientFlightFilm"
		folder.Parent = workspace
	end
	return folder
end

------------------------------------------------------------------------------------------------ light and sky

-- haze and bloom while a film holds them: written every frame, because the effects' own flashes (FXKit.kick) tween the bloom too
local GLOW = { Haze = { "Atmosphere", "Haze" }, Glare = { "Atmosphere", "Glare" }, Bloom = { "BloomEffect", "Intensity" } }
local base = nil -- as the place was built
local glow = {}
local lit = false

function FlightFilm.Light(values, seconds)
	if not base then
		FXKit.kick(0, 0.1) -- it remembers the bloom it goes back to at its first call: that must not be the film's
		base = {}
		for name, at in GLOW do
			local obj = Lighting:FindFirstChildWhichIsA(at[1])
			base[name] = obj and { Obj = obj, Prop = at[2], Value = obj[at[2]] }
		end
	end
	lit = true
	seconds /= if run then run.film.Rate else 1
	LightingFx.TweenTo(values, seconds)
	for name, b in base do
		glow[name] = { From = b.Obj[b.Prop], To = values[name] or b.Value, At = os.clock(), For = math.max(seconds, 0.001) }
	end
end

function FlightFilm.Day(zone, seconds, exposure, bloom)
	local own = if zone > 0 then ZonesConfig.Get(zone).Air else ctx.Get("CorridorVFXClient").HubLight()
	local t = table.clone(own or {})
	t.ExposureCompensation = (t.ExposureCompensation or 0) + (exposure or 0)
	t.Bloom = bloom
	FlightFilm.Light(t, seconds)
	lit = exposure ~= nil
end

local function holdGlow()
	for name, g in glow do
		local b = base[name]
		local u = math.clamp((os.clock() - g.At) / g.For, 0, 1)
		b.Obj[b.Prop] = g.From + (g.To - g.From) * u * u * (3 - 2 * u)
		if u >= 1 and not lit then
			glow[name] = nil
		end
	end
end

local away = nil -- the game's own sky and its drifting clouds while a film shows another
function FlightFilm.Sky(faces)
	if away then
		away.Own:Destroy()
		away.Sky.Parent = Lighting
		if away.Motion then
			away.Motion.Parent = workspace
		end
		away = nil
	end
	local sky = Lighting:FindFirstChildOfClass("Sky")
	if faces and sky then
		local own = sky:Clone()
		for face, id in faces do
			own["Skybox" .. face] = "rbxassetid://" .. id
		end
		away = { Own = own, Sky = sky, Motion = workspace:FindFirstChild("SkyMotion") }
		sky.Parent = nil
		if away.Motion then
			away.Motion.Parent = nil
		end
		own.Parent = Lighting
	end
end

local function lineOrder(n)
	local gui = player.PlayerGui:FindFirstChild("ImpactFX")
	if gui and gui.DisplayOrder ~= n then
		gui.DisplayOrder = n
	end
end
function FlightFilm.Lines(power, color)
	Impact.Lines(power, color)
	lineOrder(48) -- Impact's own 51 is over the bars
end

------------------------------------------------------------------------------------------------ what a film hides

function FlightFilm.Cover(into, model)
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") or d:IsA("Decal") then
			table.insert(into.Parts, d)
		elseif (d:IsA("ParticleEmitter") or d:IsA("Trail") or d:IsA("Beam") or d:IsA("Highlight") or d:IsA("Light")) and d.Enabled then
			table.insert(into.Fx, d)
		end
	end
	return into
end
function FlightFilm.Hide(into, on)
	local k = if on then 1 else 0
	for _, p in into.Parts do
		if p.LocalTransparencyModifier ~= k then
			p.LocalTransparencyModifier = k
		end
	end
	for _, e in into.Fx do
		if e.Enabled == on then
			e.Enabled = not on
		end
	end
end

-- the pet that follows him: the nearest one of its kind
local function hisPet(into)
	local vis = workspace:FindFirstChild("PetVisuals")
	local all = vis and vis:FindFirstChild("Followers")
	local species, me = player:GetAttribute("EquippedPetSpecies"), root()
	local best, near = nil, 90
	for _, m in if all and me then all:GetChildren() else {} do
		if m:IsA("Model") and m:GetAttribute("SpeciesId") == species then
			local d = (m:GetPivot().Position - me.Position).Magnitude
			if d < near then
				best, near = m, d
			end
		end
	end
	if best then
		FlightFilm.Cover(into, best)
	end
end

local function guis()
	local pg = player:FindFirstChildOfClass("PlayerGui")
	local hc = ctx.Get("HUDController")
	local hud = hc and type(hc.Gui) == "function" and hc.Gui() or nil
	return hud, pg and pg:FindFirstChild("FlightHUD")
end

local function hide(r)
	if ProximityPromptService.Enabled then -- a station's sign stood in the picture, and E opened its window over the film
		ProximityPromptService.Enabled, r.prompts = false, true
	end
	for _, g in { guis() } do
		if g.Enabled then
			g.Enabled = false
		end
	end
	local touch = r.freed or r.def.Brief == true and not r.def.NoStick
	if GuiService.TouchControlsEnabled ~= touch then
		GuiService.TouchControlsEnabled = touch
	end
	RevealUI.SetBars(not r.def.Brief)
	if r.pet then
		if #r.pet.Parts == 0 and r.frames % 15 == 0 then
			hisPet(r.pet)
		end
		FlightFilm.Hide(r.pet, true)
	end
	if r.def.Hold and r.def.Skip and not r.freed and r.frames % 15 == 0 then
		RevealUI.TapSkips(true) -- the scene before it switches the tap off as it clears up
	end
	if r.signs then -- WorldBillboards shows its signs again by its own rules, a few times a second
		for _, g in r.signs do
			if g.Enabled then
				g.Enabled = false
				r.lit[g] = true
			end
		end
	end
end

local function show(r)
	if r.prompts then
		ProximityPromptService.Enabled = true
	end
	for _, g in { guis() } do
		g.Enabled = true
	end
	GuiService.TouchControlsEnabled = true
	if r.pet then
		FlightFilm.Hide(r.pet, false)
	end
	RevealUI.SetBars(false)
	RevealUI.TapSkips(false)
	task.defer(function()
		if not run then -- a film that starts right behind this one keeps them held
			Toasts.SetHeld(false, "FlightFilm")
		end
	end)
	for g in r.lit do
		if g.Parent then
			g.Enabled = true
		end
	end
	local w = r.walk
	if w and w.hum.Parent then
		w.hum.WalkSpeed, w.hum.JumpPower, w.hum.JumpHeight = w.speed, w.power, w.height
	end
end

------------------------------------------------------------------------------------------------ the running film

local function drive()
	local r = run
	if not r then
		local v = workspace.CurrentCamera
		return v.CFrame, v.FieldOfView
	end
	r.driven = r.frames
	return r.film:View()
end

local SHOT = { Focus = Vector3.zero, Yaw = 0, Distance = 0, Height = 0, Drive = drive }

local function log(r, n)
	if r.shotN ~= n then
		if r.shotN then
			table.insert(r.lengths, string.format("%d %.2f", r.shotN, r.film.Real - r.shotAt))
		end
		r.shotN, r.shotAt = n, r.film.Real
	end
end

local function setSpeed(k)
	if fxSpeed == k then
		return
	end
	fxSpeed = k
	for _, b in bursts do
		for _, l in b.layers do
			l.e.TimeScale = k
		end
	end
end

-- The ground jumps with a blow: blocks cut from the hub's own floor, thrown up ring after ring and back. They wait under it.
-- None stand between him and the lens, where they would hide his feet.
local quakes = {}
function FlightFilm.Quake(at, radii, size, height, lens)
	local hub = workspace:FindFirstChild("HubIsland")
	local floor = hub and hub:FindFirstChild("Floor")
	if not (floor and floor:IsA("BasePart")) then
		return function() end
	end
	local top = floor.Position.Y + floor.Size.Y / 2
	local toLens = if lens then ((lens - at) * Vector3.new(1, 0, 1)).Unit else Vector3.zero
	local q = { Parts = {}, Rest = {}, Late = {}, Up = {}, Tip = {}, Now = {}, T = nil, Last = 0 }
	for i, r in radii do
		local n = math.floor(2 * math.pi * r / (size * 1.05))
		for k = 1, n do
			local a = (k + i * 0.5) / n * 2 * math.pi
			local out, s = Vector3.new(math.cos(a), 0, math.sin(a)), size * (0.84 + 0.3 * math.random())
			if out:Dot(toLens) > 0.35 then
				continue
			end
			local p = floor:Clone()
			p.Name = "Quake"
			p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow, p.Anchored = false, false, false, false, true
			p.Size = Vector3.new(s, s * 0.8, s)
			p.Color = floor.Color:Lerp(if k % 2 == 0 then Color3.new(1, 1, 1) else Color3.new(0, 0, 0), 0.07 * math.random())
			local foot = Vector3.new(at.X, top - s * 0.4 - 0.08 - 0.02 * (#q.Parts % 13), at.Z) + out * (r + size * 0.18 * (math.random() - 0.5))
			local rest = CFrame.lookAt(foot, foot + out)
			p.CFrame = rest
			p.Parent = FlightFilm.Room()
			table.insert(q.Parts, p)
			table.insert(q.Rest, rest)
			table.insert(q.Now, rest)
			table.insert(q.Late, (r - radii[1]) / 62 + 0.02 * math.random())
			table.insert(q.Up, height * (0.7 + 0.5 * math.random()) * (1 - 0.18 * (i - 1)))
			table.insert(q.Tip, -math.rad(10 + 14 * math.random()))
		end
		q.Last = (r - radii[1]) / 62 + 0.56
	end
	quakes[q] = true
	return function()
		q.T = q.T or 0
	end
end

local function dropQuake(q)
	for _, p in q.Parts do
		p:Destroy()
	end
	quakes[q] = nil
end

local function stepQuakes(dt)
	for q in quakes do
		if q.T then
			q.T += dt
			for i, rest in q.Rest do
				local x = q.T - q.Late[i]
				local h = if x <= 0 then 0 elseif x < 0.07 then 1 - (1 - x / 0.07) ^ 2 else 1 - math.clamp((x - 0.07) / 0.44, 0, 1) ^ 2
				q.Now[i] = rest * CFrame.new(0, q.Up[i] * h, 0) * CFrame.Angles(q.Tip[i] * h, 0, 0)
			end
			workspace:BulkMoveTo(q.Parts, q.Now, Enum.BulkMoveMode.FireCFrameChanged)
			if q.T > q.Last then
				dropQuake(q)
			end
		end
	end
end

local function finish(why)
	local r = run
	if not r then
		return
	end
	run = nil
	if STUDIO then
		log(r, -1)
		player:SetAttribute("FilmLog", string.format("%s | %s | total %.2f s | shots %s", r.def.Name, why, r.film.Real, table.concat(r.lengths, ", ")))
	end
	player:SetAttribute("FilmName", nil)
	r.film:Stop()
	setSpeed(1)
	for q in quakes do -- the blow never came
		if not q.T then
			dropQuake(q)
		end
	end
	show(r)
	if r.def.Double then
		r.def.Double.Destroy()
	end
	if r.lamp then
		r.lamp:Destroy()
	end
	lineOrder(51)
	FlightFilm.Sky()
	if lit then
		FlightFilm.Day(if State.Run then State.Run.ZoneId or 1 else 0, 0.4)
	end
	State.FilmPose = nil
	if r.rig then
		State.BodyPosed = nil
		if r.def.Mode == "Default" then
			BodyPose.Release(r.rig)
		end
	end
	if r.def.Busy and State.CineBusy == r.def.Busy then
		State.CineBusy = nil
	end
	local cam = ctx.Get("CameraController")
	if cam and cam.GetMode() == "Cutscene" and cam.GetShot() == SHOT then -- (it was asked how long ago the lens had moved: a hit-stop of five frames counted as another scene, and the camera stayed behind for the whole flight)
		cam.SetMode(r.def.Mode or "Flight")
		if r.def.Mode ~= "Default" then
			cam.SetCutsceneShot(SHOT) -- a driven shot ends SetMode's blend, and the flight view ignores it: the film's last view already is this one
		end
	end
	if r.def.Done then
		local ok, err = pcall(r.def.Done, why)
		if not ok then
			warn("[FlightFilm] " .. r.def.Name .. " Done: " .. tostring(err))
		end
	end
	if r.args and not r.begun and why ~= "Died" and why ~= "Abort" then -- the server's run is under way: fly it
		r.begin(table.unpack(r.args, 1, r.args.n))
	end
end

local function skip()
	local r = run
	if r and r.def.Skip and not r.skipped and r.film.Real >= (r.def.SkipAfter or SKIP_AFTER) then
		r.skipped = true
		State.PlaySfx("FilmEnd")
	end
end

local function qa()
	return if STUDIO then player:GetAttribute("QAFilmSpeed") or 1 else 1
end

local function advance(r, dt)
	local film, def = r.film, r.def
	local char = player.Character
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	if not hum or hum.Health <= 0 or not root() then
		finish("Died")
		return
	end
	local cam = ctx.Get("CameraController")
	r.frames += 1
	if cam.GetMode() ~= "Cutscene" or cam.GetShot() ~= SHOT then
		if not def.Hold then
			finish("Camera") -- another scene took it
			return
		end
		cam.SetMode("Cutscene")
		cam.SetCutsceneShot(SHOT)
	end
	if def.Pace and State.Run then -- a fast film flew him faster than his wings can: the server refused the rings he took
		film.Top = math.max(1, State.Run.MaxSpeed / math.max(1, def.Pace(film) * film.Speed))
	end
	local w = def.Wait
	local ready = not w or film.T >= w.At or w.Ready()
	if r.skipped and ready and film.T < def.Skip then
		film:Jump(def.Skip)
		film.Skipped = true
	elseif ready then
		film:Step(dt)
	else
		local k = math.clamp((w.At - 0.001 - film.T) / FilmSpeed.Rate(), 0, dt)
		film:Step(k)
		film.Real += dt - k -- the picture keeps swaying while the clock stands
	end
	if run ~= r then
		return
	end
	setSpeed(film.Speed * film.Rate * qa())
	if def.Step then
		def.Step(film, dt * film.Rate)
	end
	if run ~= r then
		return
	end
	if not r.freed and film.T >= (def.Free or film.Length) then
		r.freed = true
		RevealUI.TapSkips(false)
		FilmSpeed.Free()
	end
	hide(r)
	log(r, (film:Shot()))
	if film.T >= film.Length - 1e-4 then
		finish("End")
	elseif film.Real - film.Held > r.limit then
		warn("[FlightFilm] " .. def.Name .. " ran over its time")
		finish("End")
	end
end

local function step(dt)
	holdGlow()
	stepQuakes(math.min(dt, 0.1) * fxSpeed)
	local r = run
	if not r then
		return
	end
	local ok, err = pcall(advance, r, math.min(dt, 0.1) * qa())
	if not ok then
		warn("[FlightFilm] " .. r.def.Name .. ": " .. tostring(err))
		finish("Error")
	end
end

local function pose(dt)
	local r = run
	if r and r.def.Double then
		r.def.Double.Body(math.min(dt, 0.1) * fxSpeed)
	end
	if not (r and r.def.Body) then
		return
	end
	local char = player.Character
	if not r.rig or r.rig.char ~= char then
		r.rig = char and BodyPose.Bind(char)
	end
	if r.rig then
		State.BodyPosed = true
		local ok, err = pcall(r.def.Body, r.film, dt * r.film.Rate, r.rig)
		if not ok then
			warn("[FlightFilm] " .. r.def.Name .. " Body: " .. tostring(err))
			finish("Error")
		end
	end
end

function FlightFilm.Play(def)
	finish("Replaced")
	local cam, view = ctx.Get("CameraController"), workspace.CurrentCamera
	if not (cam and view and root()) then
		return nil
	end
	local o = def.Film
	o.Sfx = function(key, opts)
		State.PlaySfx(key, opts)
	end
	o.Shake = function(m, s)
		State.Signals.CameraShake:Fire(m, s)
	end
	local film = Film.new(o)
	film.view, film.fovNow = view.CFrame, view.FieldOfView -- a first shot with Blend moves over from the live picture
	run = { film = film, def = def, limit = film:Seconds() + SPARE, frames = 0, driven = 0, lit = {}, lengths = {}, skipped = def.Skip ~= nil and def.Skipped == true, freed = false }
	if def.NoSigns then
		run.signs = {}
		for _, g in workspace:QueryDescendants("BillboardGui") do
			if g.Name ~= "CloudPuff" then -- a film's own clouds (Cine/CloudWall) are pictures too
				table.insert(run.signs, g)
			end
		end
	end
	if def.Still then
		local h = player.Character:FindFirstChildOfClass("Humanoid")
		local speed, power, height = FlightFilm.Stride(h)
		run.walk = { hum = h, speed = speed, power = power, height = height }
		h.WalkSpeed, h.JumpPower, h.JumpHeight = 0, 0, 0
	end
	if def.Alone then
		run.pet = { Parts = {}, Fx = {} }
	end
	if def.Busy then
		State.CineBusy = def.Busy
	end
	FilmSpeed.Brief = def.Brief == true
	player:SetAttribute("FilmName", def.Name)
	Toasts.SetHeld(true, "FlightFilm")
	RevealUI.TapSkips(def.Skip ~= nil)
	cam.SetMode("Cutscene")
	cam.SetCutsceneShot(SHOT)
	hide(run)
	return film
end

function FlightFilm.Load(name)
	local ok, r = pcall(function()
		return require(script.Parent:WaitForChild(name, 5))
	end)
	if not ok then
		warn("[FlightFilm] " .. name .. ": " .. tostring(r))
	end
	return if ok then r else nil
end

function FlightFilm.Run(name, args)
	local ok, r = pcall(function()
		return require(script.Parent:WaitForChild(name, 5)).Play(args)
	end)
	if not ok then
		warn("[FlightFilm] " .. name .. ": " .. tostring(r))
		finish("Error")
		return nil
	end
	return r
end

function FlightFilm.Now()
	if run then
		return run.film, run.def
	end
	return nil
end

function FlightFilm.Stop(why)
	finish(why or "Abort")
end

-- His own walking speed and jump, for whoever holds him still and gives them back. 0 = another scene holds him already: then
-- what characters are born with, for a 0 that is kept and given back leaves him standing for good.
function FlightFilm.Stride(h)
	local born = game:GetService("StarterPlayer")
	return if h.WalkSpeed > 0 then h.WalkSpeed else born.CharacterWalkSpeed, if h.JumpPower > 0 then h.JumpPower else born.CharacterJumpPower,
		if h.JumpHeight > 0 then h.JumpHeight else born.CharacterJumpHeight
end

function FlightFilm.Flown()
	local r = run
	if r and r.def.Pace then
		return r.def.Pace(r.film), r.film.Speed * r.film.Rate * qa()
	end
	return nil
end

function FlightFilm.HoldRun(fn, ...)
	local r = run
	if not (r and r.def.HoldsRun) or r.begun then
		return false
	end
	r.begin, r.args = fn, table.pack(...)
	return true
end

function FlightFilm.Answered()
	return run ~= nil and run.args ~= nil
end

function FlightFilm.BeginRun()
	local r = run
	if r and r.args and not r.begun then
		r.begun = true
		r.begin(table.unpack(r.args, 1, r.args.n))
	end
end

function FlightFilm.Lean(name, w)
	if not name or w <= 0 then
		State.FilmPose = nil
		return
	end
	local p = State.FilmPose
	if not p then
		p = {}
		State.FilmPose = p
	end
	p.Name, p.W = name, w
end

function FlightFilm.Path(p, times)
	local n, len, total = #p, { 0 }, 0
	for i = 2, n do
		len[i] = if times then times[i] - times[i - 1] else math.max((p[i] - p[i - 1]).Magnitude, 1e-3)
		total += len[i]
	end
	local head = table.create(n) -- the direction at each point: its two sides, the nearer one weighs more (as Film's own curves)
	for k = 1, n do
		if times and (k == 1 or k == n) then
			head[k] = Vector3.zero
		elseif k == 1 then
			head[k] = (p[2] - p[1]) / len[2]
		elseif k == n then
			head[k] = (p[n] - p[n - 1]) / len[n]
		else
			head[k] = ((p[k] - p[k - 1]) / len[k] * len[k + 1] + (p[k + 1] - p[k]) / len[k + 1] * len[k]) / (len[k] + len[k + 1])
		end
	end
	return function(u)
		local want, i = if times then math.clamp(u - times[1], 0, total) else math.clamp(u, 0, 1) * total, 2
		while i < n and want > len[i] do
			want -= len[i]
			i += 1
		end
		local h = len[i]
		local t = math.clamp(want / h, 0, 1)
		local t2, t3 = t * t, t * t * t
		return p[i - 1] * (2 * t3 - 3 * t2 + 1) + head[i - 1] * h * (t3 - 2 * t2 + t) + p[i] * (3 * t2 - 2 * t3) + head[i] * h * (t3 - t2)
	end, total
end

function FlightFilm.Chase(at)
	local p = root()
	at = at or if p then p.Position else Vector3.zero
	return at - CorridorMath.DIR * CHASE.Back + CorridorMath.UP * CHASE.Up, at + CorridorMath.DIR * CHASE.Ahead
end

function FlightFilm.FaceToChase(clock, from, to, since)
	local function part(late) -- slow at both ends
		local u = math.clamp((clock() - from - late) / (to - from - late), 0, 1)
		return u * u * u * (u * (u * 6 - 15) + 10)
	end
	return function()
		local w, p = part(0), root().Position
		local x = math.max(0, clock() - since)
		local creep = x * x / (x + 0.25) * (1 - w)
		local a = math.rad(15.8 + (180 - 15.8) * w + 12 * creep)
		local far = 9.55 + (CHASE.Back - 9.55) * w - math.min(creep, 1.8) + 4 * math.sin(math.pi * w)
		return p + CorridorMath.DIR * math.cos(a) * far + CorridorMath.RIGHT * math.sin(a) * far + CorridorMath.UP * (-0.4 + (CHASE.Up + 0.4) * w + 3 * math.sin(math.pi * w))
	end, function()
		local _, look = FlightFilm.Chase()
		local h = player.Character and player.Character:FindFirstChild("Head")
		return (if h then h.Position else root().Position):Lerp(look, part(0.6)) -- on him until the lens is nearly behind him, or he slides out of the picture
	end
end

function FlightFilm.SkipWanted()
	return run ~= nil and run.skipped
end

------------------------------------------------------------------------------------------------ effects and props

function FlightFilm.Fx(name, layers)
	local b = bursts[name]
	if not b or not b.part.Parent then
		b = FXKit.burst(FlightFilm.Room(), name, layers)
		bursts[name] = b
	end
	return b
end

function FlightFilm.Emit(name, cf, color, scale)
	local b = bursts[name]
	if b then
		FXKit.play(b, cf, color, scale, nil, FXKit.Global)
	end
end

function FlightFilm.Drum(tex, n, speed, size, life, color, more)
	if not tex then
		return nil
	end
	local spec = { tex = tex, life = life, size = FXKit.seq(size, 0.25), alpha = FXKit.fade(0.25, 0.08, 0.45), color = color, speed = speed, drag = 1.9, light = 0.15, influence = 0.5,
		spread = Vector2.new(7, 7), shape = Enum.ParticleEmitterShape.Cylinder, style = Enum.ParticleEmitterShapeStyle.Surface, accel = Vector3.new(0, 3, 0), spin = NumberRange.new(-70, 70) }
	for k, v in more or {} do
		spec[k] = v
	end
	return { n = n, spec = spec }
end

-- Dust, grass and petals racing away over the ground from a blow: to both sides and ahead (the holder's Front), never back at
-- the lens, which stands close behind it. Half of each fan goes into the floor.
function FlightFilm.GroundRing(name, wide, thin)
	local T, C, layers = FXKit.T, Color3.fromRGB, {}
	local function fan(tex, n, speed, size, life, color, more)
		for _, dir in { Enum.NormalId.Left, Enum.NormalId.Right, Enum.NormalId.Front } do
			local l = FlightFilm.Drum(tex, n, speed, size, life, color, more)
			if l then
				l.spec.dir, l.spec.shape, l.spec.style, l.spec.spread = dir, Enum.ParticleEmitterShape.Box, nil, Vector2.new(30, 30)
				table.insert(layers, l)
			end
		end
	end
	local book = if T.smoke then "once" else nil
	local dust = FXKit.cs(C(255, 252, 238), C(222, 240, 205))
	if thin then
		fan(T.smoke or T.dust, 7, NumberRange.new(40, 62), { 1.4, 3, 4.2 }, NumberRange.new(0.25, 0.42), dust, { book = book, light = 0, influence = 1, alpha = FXKit.fade(0.62, 0.1, 0.3) })
		fan(T.petal, 8, NumberRange.new(30, 56), { 0.5, 0.45, 0.25 }, NumberRange.new(0.6, 1), FXKit.cs(C(120, 205, 92), C(168, 226, 120)), { light = 0, influence = 1, alpha = FXKit.fade(0, 0.02, 0.8), accel = Vector3.new(0, -30, 0), spin = NumberRange.new(-300, 300) })
		fan(T.petal, 5, NumberRange.new(30, 60), { 0.5, 0.45, 0.25 }, NumberRange.new(0.8, 1.3), FXKit.cs(C(255, 190, 226)), { alpha = FXKit.fade(0, 0.05, 0.7), accel = Vector3.new(0, -6, 0), spin = NumberRange.new(-240, 240) })
		fan(T.line, 6, NumberRange.new(70, 120), { 2.2, 4.5, 1 }, NumberRange.new(0.16, 0.3), FXKit.cs(C(255, 255, 255), C(255, 226, 170)), { orient = Enum.ParticleOrientation.VelocityParallel, rot = NumberRange.new(90), spin = NumberRange.new(0), light = 0.7, influence = 0, accel = Vector3.zero, alpha = FXKit.fade(0.35, 0.1, 0.5) })
	else
		fan(T.smoke or T.dust, 12, NumberRange.new(46, 74), { 3, 6, 9 }, NumberRange.new(0.8, 1.3), dust, { book = book, light = 0, influence = 1, alpha = FXKit.fade(0.66, 0.1, 0.4) })
	end
	local b = FlightFilm.Fx(name, layers)
	b.part.Size = Vector3.new(wide, 1.6, wide)
	return b
end

function FlightFilm.Prop(name, scale)
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local props = assets and assets:FindFirstChild("CorridorProps")
	local src = props and props:FindFirstChild(name)
	if not src then
		return nil
	end
	local m = src:Clone()
	for _, d in m:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored, d.CanCollide, d.CanTouch, d.CanQuery, d.CastShadow = true, false, false, false, false
		end
	end
	if scale and scale ~= 1 then
		m:ScaleTo(m:GetScale() * scale)
	end
	return m
end

function FlightFilm.Cloud(name, scale, cf, color)
	local src = CutsceneArt.FilmCloud(name)
	if not src then
		return nil
	end
	local p = src:Clone()
	p:ClearAllChildren()
	p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow, p.Transparency = true, false, false, false, false, 0
	p.Size, p.Color, p.CFrame = src.Size * scale, color, cf
	p.Parent = FlightFilm.Room()
	return p
end

-- A branching strike out of the sky onto `at`: a white core in a wide glow. down = on from there into the depth;
-- near = for a lens close to it: short steps, longer and thicker the further they are from `at`
function FlightFilm.Bolt(at, color, wide, down, near)
	local holder = Instance.new("Part")
	holder.Name = "FilmBolt"
	holder.Anchored, holder.CanCollide, holder.CanTouch, holder.CanQuery, holder.CastShadow = true, false, false, false, false
	holder.Transparency, holder.Size, holder.CFrame = 1, Vector3.one, CFrame.new(at) * CFrame.Angles(if down then math.pi else 0, 0, 0)
	local rng = Random.new()
	local function strike(from, lean, up, step, w, forks)
		local a, y = from, 0
		while y < up do
			y += step * rng:NextNumber(0.7, 1.2)
			local b = from + lean * y + Vector3.new(rng:NextNumber(-0.5, 0.5), 0, rng:NextNumber(-0.5, 0.5)) * step
			local s = Instance.new("Part")
			s.Anchored, s.CanCollide, s.CanTouch, s.CanQuery, s.CastShadow = true, false, false, false, false
			s.Material, s.Color = Enum.Material.Neon, Color3.new(1, 1, 1):Lerp(color, 0.25)
			s.Size, s.CFrame = Vector3.new(w, w, (b - a).Magnitude + w * 0.7), holder.CFrame * CFrame.lookAt((a + b) / 2, b)
			s.Parent = holder
			if forks > 0 and rng:NextNumber() < 0.35 then
				strike(b, Vector3.new(rng:NextNumber(-1, 1), 1, rng:NextNumber(-1, 1)), step * 3, step * 0.6, w * 0.5, forks - 1)
			end
			a = b
			if near then
				step, w = step * 1.15, w * 1.15
			end
		end
	end
	local w = (wide or 14) * 0.4
	strike(Vector3.zero, Vector3.yAxis, 420, near or 44, w, if not near then 2 elseif down then 0 else 1)
	if FXKit.T.beamSoft then -- the light round it: one straight shaft, because the ends of many short ones show as squares
		local s = Instance.new("Beam")
		for i, y in { 0, 420 } do
			local p = Instance.new("Attachment")
			p.Position, p.Parent = Vector3.new(0, y, 0), holder
			s["Attachment" .. i - 1], s["Width" .. i - 1] = p, w * (if near and i == 2 then 40 else 9)
		end
		s.Texture, s.TextureMode, s.TextureSpeed = FXKit.T.beamSoft, Enum.TextureMode.Stretch, 0
		s.Color, s.Transparency = ColorSequence.new(color), NumberSequence.new(0.5)
		s.LightEmission, s.LightInfluence, s.FaceCamera, s.Segments = 1, 0, true, 1
		s.Parent = holder
	end
	holder.Parent = FlightFilm.Room()
	for i, x in { 0.07, 0.13, 0.24 } do
		task.delay(x, function()
			if i == 3 then
				holder:Destroy()
			else
				holder.Parent = if i == 2 then FlightFilm.Room() else nil
			end
		end)
	end
end

function FlightFilm.Lamp()
	local r, p = run, root()
	if not (r and p) then
		return
	end
	if not r.lamp then
		local light = Instance.new("PointLight")
		r.lamp = Instance.new("Attachment")
		light.Color, light.Range, light.Brightness, light.Shadows = Color3.fromRGB(255, 236, 206), 14, 1.4, false
		light.Parent, r.lamp.Parent = r.lamp, p
	end
	local to = (r.film.view.Position - p.Position).Unit
	r.lamp.WorldPosition = p.Position + to * (4.5 + 5 * FlightFilm.Behind(p.CFrame, to)) + Vector3.new(0, 2.5, 0)
end

function FlightFilm.Behind(cf, to)
	return math.max(-cf.LookVector:Dot(to), 0)
end

function FlightFilm.Get(name)
	return ctx.Get(name)
end

function FlightFilm.Init(c)
	if ctx then
		return
	end
	ctx, State = c, c.State
	FlightFilm.State = State
	RevealUI.SkipPressed:Connect(skip)
	FilmSpeed.Init(c)
	RunService:BindToRenderStep("ConstellationFlightFilm", Enum.RenderPriority.Camera.Value - 2, c.PerfStats.Wrap("FlightFilm", step))
	RunService.PreSimulation:Connect(c.PerfStats.Wrap("FlightFilm", pose))
	if STUDIO then -- tools/film_lab.py: QACalm = Reduce Shakes; QAFlightFilm = JSON { Film, Args } plays one of these films at once, where he stands
		player:GetAttributeChangedSignal("QACalm"):Connect(function()
			State.Settings.ReducedMotion = player:GetAttribute("QACalm") == true
			State.Signals.SettingsChanged:Fire(State.Settings) -- the words and windows follow too, as with the real switch
		end)
		player:GetAttributeChangedSignal("QAFlightFilm"):Connect(function()
			local ok, q = pcall(HttpService.JSONDecode, HttpService, player:GetAttribute("QAFlightFilm"))
			if ok and type(q) == "table" then
				if q.Args and q.Args.Ask then -- the opening film asks for its flight: the lab starts one
					player:SetAttribute("QAAsk", nil)
					q.Args.Ask = function()
						player:SetAttribute("QAAsk", true)
					end
				end
				FlightFilm.Run(q.Film, q.Args)
				task.delay(0.2, function() -- what the homecoming's pets wait for
					State.Signals.RevealFinished:Fire()
				end)
			end
		end)
	end
	task.spawn(function() -- a beam whose picture is still on its way is drawn as a flat white board
		local list = {}
		for _, id in { FXKit.T.beamSoft or "", FXKit.T.godray or "" } do
			local d = Instance.new("Decal")
			d.Texture = id
			table.insert(list, d)
		end
		pcall(ContentProvider.PreloadAsync, ContentProvider, list)
	end)
end

return FlightFilm
