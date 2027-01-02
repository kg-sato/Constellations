--!strict
-- FilmSpeed (owner, 2026-12-22: "Make sure that after the first cutscene, theres an option or something similar to speed the
-- next ones up"): how fast the films' clocks run, and the round button that changes it. The button, a double arrow and no words,
-- stands at the right in a film's lower black bar, in every film but the very first one a player sees. One press and this film
-- and all later ones run twice as fast; the next press, as before. The choice is the setting "Fast Cutscenes", so it is saved.
-- Cine/Film asks Rate() every frame; a film with a clock of its own multiplies its dt by it and says Show(true) while it runs.
--   Rate() -> 1, or FAST while the player has faster films on
--   Set(fast)       for this session only: the button and the settings window save it
--   Show(on)        the button, for a film with a clock of its own (a film on Cine/Film shows it by itself: attribute FilmShot)
--   Free(now)       he has his controls back before the film is over: the button goes, it would lie under a thumb on a phone; now = at once, two others
--                   take its place (UI/PenOffer)
--   Brief           true while a film plays that is too short for the button (FlightFilm)
--   Whole()         a film that has a whole and short versions, its first time in a session: whole? In a player's first session
--                   always, later every other time, or each day would open with the same films (owner, 2026-12-23: "non repetitive
--                   so that its never boring")
--   Init(ctx)       once (FlightFilm.Init)
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local FilmSpeed = { Brief = false }

local FAST = 2
local BAR = 0.09 -- of the screen's height: the film's black bars (UI/RevealUI)
local on = false

local State: any = nil
local hubAction: RemoteEvent? = nil
local UITheme: any = nil -- loaded with the button, so that the clock can be tested alone (tools/gates/film_test.luau)
local gui: ScreenGui? = nil
local holder: Frame, face: TextButton
local arrows: { any } = {}
local runs: { Tween } = {}
local out: UDim2, into: UDim2 = UDim2.new(), UDim2.new() -- below the screen, and in the bar
local shown, asked = false, false
local first: boolean? = nil -- the running film is the very first one he sees: asked once, as this session's first film begins
local newcomer: boolean? = nil -- this is his first session: asked once, BestZone is 0 until his first landing
local free = false -- the running film has given him his controls back
local token, saving = 0, 0

function FilmSpeed.Rate(): number
	return if on then FAST else 1
end

local function isNew(): boolean
	if newcomer == nil then
		newcomer = (tonumber(Players.LocalPlayer:GetAttribute("BestZone")) or 0) < 1
	end
	return newcomer :: boolean
end

function FilmSpeed.Whole(): boolean
	return isNew() or math.random(2) == 1
end

-- lit green like a setting that is on, its arrows running
local function paint()
	if not gui then
		return
	end
	local fill = face:FindFirstChildOfClass("UIGradient") :: UIGradient
	fill.Color = UITheme.candySeq(if on then UITheme.Gradients.Lime else UITheme.HUD_TILE)
	for _, t in runs do
		t:Cancel()
	end
	table.clear(runs)
	for i, a in arrows do
		a.Position = UDim2.fromScale(0.185 + 0.21 * i, 0.5)
		if on and shown and not (UITheme.Motion and UITheme.Motion.reduced) then
			local t = TweenService:Create(a, TweenInfo.new(0.28, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true, 0.07 * i), { Position = a.Position + UDim2.fromScale(0.05, 0) })
			t:Play()
			table.insert(runs, t)
		end
	end
end

function FilmSpeed.Set(fast: boolean)
	if on ~= fast then
		on = fast
		paint()
	end
end

local function press()
	if not shown then -- on its way out it may lie under the thumb that jumps
		return
	end
	FilmSpeed.Set(not on)
	State.Settings.FastCutscenes = on
	State.Signals.SettingsChanged:Fire(State.Settings)
	saving += 1
	local mine = saving
	task.delay(0.5, function() -- the last of several quick presses is the one that is saved
		if mine == saving and hubAction then
			hubAction:FireServer("SetSettings", { FastCutscenes = on })
		end
	end)
end

-- in the middle of the bar; a phone's bar is lower than a finger needs, so there the button looks out over its edge
local function layout()
	local g, cam = gui, workspace.CurrentCamera
	if not (g and cam) then
		return
	end
	local w, h, full = g.AbsoluteSize.X, g.AbsoluteSize.Y, cam.ViewportSize.Y
	if w < 1 or h < 1 then
		return
	end
	local touch = UITheme.metrics(g).Touch
	local size = if touch then math.max(UITheme.TOUCH_PX, 0.66 * BAR * full) else 0.66 * BAR * full
	local up = math.max(BAR * full / 2, size / 2 + 3) - math.max(0, full - h) -- from the safe area's lower edge
	holder.Size = UDim2.fromScale(size / w, size / h)
	into = UDim2.fromScale(1 - (0.75 * size + 0.02 * full) / w, 1 - up / h)
	out = into + UDim2.fromScale(0, 2 * BAR * full / h)
	holder.Position = if shown then into else out
end

local function build()
	UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme") :: ModuleScript) :: any
	-- over the full-screen button that takes the skip (UI/RevealUI, 53) and the QTE (54): a press here is never one of those
	local g = UITheme.screenGui(Players.LocalPlayer:WaitForChild("PlayerGui"), "FilmSpeed", 55)
	g.ScreenInsets, g.ClipToDeviceSafeArea = Enum.ScreenInsets.DeviceSafeInsets, false
	g.Enabled = false
	holder = UITheme.frame(g, { Name = "Holder", Transparency = 1 })
	face = UITheme.hudTile(UITheme.candyButton(holder, { Name = "FilmSpeed", Tile = true, Size = UDim2.fromScale(1, 1), Corner = 0.5, OnActivated = press }))
	face.Selectable = false
	for i = 1, 2 do
		arrows[i] = UITheme.icon(face, "icon_chevron", { Name = "Arrow" .. i, Size = UDim2.fromScale(0.62, 0.62), ZIndex = face.ZIndex + i })
	end
	gui = g
	layout()
	g:GetPropertyChangedSignal("AbsoluteSize"):Connect(layout)
end

local function refresh()
	local film = asked or Players.LocalPlayer:GetAttribute("FilmShot") ~= nil
	if film and first == nil then
		first = isNew()
	end
	local want = film and not free and not first and not FilmSpeed.Brief
	token += 1
	local mine = token
	if want and not shown then
		if not gui then
			build()
		end
		local g = gui :: ScreenGui
		if not g.Enabled then -- else it is on its way out: it turns round where it is
			layout()
			g.Enabled = true
		end
		shown, face.Active = true, true
		paint()
		TweenService:Create(holder, TweenInfo.new(0.4, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Position = into }):Play() -- with the bar
	elseif shown and not want then -- with the bar, too
		shown, face.Active = false, false -- on its way out it lies over a phone's jump button for a moment: a tap goes through
		paint()
		TweenService:Create(holder, TweenInfo.new(0.3, Enum.EasingStyle.Quad, Enum.EasingDirection.In), { Position = out }):Play()
		task.delay(0.35, function()
			if not shown and gui then
				gui.Enabled = false
			end
		end)
	end
	if not film then
		task.delay(0.3, function() -- one film often starts right behind another
			if mine == token then
				first = false
			end
		end)
	end
end

function FilmSpeed.Show(yes: boolean)
	if asked ~= yes then
		asked = yes
		refresh()
	end
end

function FilmSpeed.Free(now: boolean?)
	free = true
	refresh()
	if now and gui then
		gui.Enabled = false
	end
end

function FilmSpeed.Init(ctx: any)
	State = ctx.State
	hubAction = ctx.Remotes.Get("HubAction")
	FilmSpeed.Set(State.Settings.FastCutscenes == true)
	State.Signals.SettingsChanged:Connect(function(s: any)
		FilmSpeed.Set(s.FastCutscenes == true)
	end)
	Players.LocalPlayer:GetAttributeChangedSignal("FilmShot"):Connect(function()
		if (Players.LocalPlayer:GetAttribute("FilmShot") or 1) == 1 then -- a new film, or none
			free = false
		end
		refresh()
	end)
	task.delay(20, function() -- 2026-12-23: its arrows' picture is here before a film shows them; they came as two blue stand-in discs
		if not gui then
			build()
		end
	end)
end

return FilmSpeed
