--!nocheck
-- TutorialClient (S5, Wave 3): progressive FTUE, GDD 6A. FtueStep (server; replicated attribute + snapshot) counts the
-- finished steps. This module watches real events (attributes, signals, open windows) and sends HubAction "SetFtueStep"
-- { Step = n + 1 } one step at a time, never on a timer, so a rejoin resumes from FtueStep.
-- Day 17 (owner: "spawn them mid flight, give them a good pet then a fast tutorial"): a new player opens in the air on
-- FlightServer's intro flight (a steering hint here until two rings), lands with the starter pet, then:
--   0 -> 1  first pet          (PetCount > 0: the intro landing; the old pad hints only when the intro never ran)
--   1 -> 2  see the pet        (the Pets bag opened; a gold ring pulses on the Pets button)
--   2 -> 3  pet in the pen     (any PlotSlots[i].PetUid: PLACE IN PEN in the bag (ring on it) or ADD A PET at a pen
--                               space; the guide points at Pedestal 1)
--   3 -> 4  launch             (FlightState Launching / Flying / ...: the pad's short scene, LAUNCH + the timing bar)
--   4 -> 5  first wings        (WingTier >= 2 or any Levels; the server then sets TutorialDone and raises Overdrive to
--                               EventsConfig.Overdrive.TutorialGrant)
-- Later progress counts for earlier steps, so a returning player skips ahead. One short objective at a time (<= 34
-- characters, hub only, never over a window), plus a gold path beam from the player's feet and a light cone over the
-- target (client-only parts under the camera: Launch Pad, the player's own Pedestal 1, the Wing Shop). SKIP TUTORIAL
-- (bottom centre, hub only, hidden under windows and while training) sends the remaining steps.
-- The Shop / Daily sidebar cells (and the Pets screen AUTO button) stay hidden until step 5, then pop back in
-- (HUDController.SetChromeHidden). Nothing shows once TutorialDone and FtueStep >= 5 (saves from before Day 17 sit at 6).
-- Day 19 (owner: "a more immersive / cinematic first playthrough / tutorial"), with the ModuleScripts in Tutorial/:
--   the objective is Throw Food For Animals' blue top banner with the step's icon, a "1/4" counter and a check-off
--   (Tutorial/ObjectiveBanner; HUDController.SetCoach is only the fallback when that module is missing);
--   the intro flight opens under letterbox bars with a chapter card, then the steering hint, and the bars leave with
--   the hint or at the stall, before the landing reveal (Tutorial/TutorialCine; an overlay, the flight is untouched);
--   the first time the new player stands still in the hub at step 1 a skippable camera tour of about 6 s shows the
--   Launch Pad, the two stations and the own pen (TutorialCine.StartTour: once a session, every gate is listed there).
-- No per-frame work: a 4 Hz check (PerfStats "TutorialClient") plus deferred kicks from signals and attributes (the
-- tour runs its own Heartbeat for its 6 s only).
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local WorldConfig = require(Config:WaitForChild("WorldConfig"))
local WingsConfig = require(Config:WaitForChild("WingsConfig"))
local EventsConfig = require(Config:WaitForChild("EventsConfig"))
local ZonesConfig = require(Config:WaitForChild("ZonesConfig"))

local Tutorial = {}
-- Day 8 (Flight/FXKit): textures for the guide once uploaded (nil = the plain Day 3 beams, as before)
local okKit, FXKit = pcall(function()
	return require(script.Parent:WaitForChild("Flight"):WaitForChild("FXKit", 5))
end)
local KIT = if okKit and type(FXKit) == "table" then FXKit else nil
-- Day 19: this module's own pieces (ModuleScripts in the folder Tutorial; ClientBootstrap has copied every script
-- before it requires this one, so no wait). A piece that is missing or fails turns into nil and the rest goes on.
local function piece(name)
	local ok, mod = pcall(function()
		return require(script.Parent:FindFirstChild("Tutorial"):FindFirstChild(name))
	end)
	if ok and type(mod) == "table" then
		return mod
	end
	warn("[TutorialClient] Tutorial." .. name .. " did not load: " .. tostring(mod))
	return nil
end
local Banner = piece("ObjectiveBanner") -- nil = HUDController's plain coach line
local Cine = piece("TutorialCine") -- nil = no letterbox, chapter card or hub tour

local HUB = WorldConfig.Hub
local LAST_STEP = 5 -- Day 17: the Overdrive step (6) is gone; the first wings finish the tutorial
local REVEAL_STEP = 5 -- secondary chrome comes back with the first upgrade
local SECONDARY = { Shop = true, Daily = true } -- Day 14: the Index button stays (it replaced VIEW ODDS)
local AWAY = { Launching = true, Flying = true, Diving = true, Revealing = true }
local RESEND = 3 -- seconds before an unanswered SetFtueStep is sent again
local ARRIVED = 9 -- studs: the path beam hides once the player stands at the target (the cone stays)
local GOLD = Color3.fromRGB(255, 214, 90)
local HINT_RINGS = 2 -- the intro's steering hint hides after this many rings
local HINT_SECONDS = 7 -- or after this long in the air
-- Day 19, seconds into the intro flight: the chapter card comes up (the loading screen has thinned out by then), stays,
-- and the steering hint follows it
local INTRO_CARD_AT, INTRO_CARD_SECONDS, INTRO_HINT_AT = 0.9, 1.8, 3
-- Day 19, the hub tour: the banner waits this long for it after the first chance, every gate must stay open this long
-- before it starts, and it is dropped for the session this long after the first chance (a player who keeps moving)
local TOUR_GRACE, TOUR_CALM, TOUR_WINDOW = 1, 0.75, 12

local lp = Players.LocalPlayer
local State, hud, camRef = nil, nil, nil
local finished = false
local pendingStep, pendingAt = -1, 0
local chromeHidden = nil -- last value sent to the HUD (nil = nothing sent yet)
local loadedAt = nil
local lastStep = nil
local guide = {} -- Root (anchor part under the camera), PathEnd, ConeBase, ConeTop, Path, Cone, Foot (on the HRP), Spark (Day 8 twinkles)
local queued = false
local tickFn = nil -- tick, PerfStats-wrapped in Start

local function num(v)
	local n = tonumber(v)
	return if n and n == n then n else 0
end

local function profile()
	return (State and State.Profile) or {}
end

local function step()
	return math.max(num(lp:GetAttribute("FtueStep")), num(profile().FtueStep))
end

local function tutorialDone()
	return profile().TutorialDone == true or lp:GetAttribute("TutorialDone") == true
end

local function root()
	local c = lp.Character
	local h = c and c:FindFirstChild("HumanoidRootPart")
	return if h and h:IsA("BasePart") then h else nil
end

local function flat(a, b)
	return Vector2.new(a.X - b.X, a.Z - b.Z).Magnitude
end

---------------------------------------------------------------------------------------------------------- progress
local function petCount()
	local n = num(lp:GetAttribute("PetCount"))
	if n > 0 then
		return n
	end
	local owned = profile().OwnedPets
	if type(owned) == "table" and next(owned) ~= nil then
		return 1
	end
	return 0
end

local function flewBefore()
	return num(profile().BestDistance) > 0 or petCount() > 0
end

local function petPlaced()
	local slots = profile().PlotSlots
	if type(slots) ~= "table" then
		return false
	end
	for _, s in slots do
		if type(s) == "table" and type(s.PetUid) == "string" and s.PetUid ~= "" then
			return true
		end
	end
	return false
end

local function upgraded()
	if num(lp:GetAttribute("WingTier")) >= 2 then
		return true
	end
	local u = profile().Levels
	if type(u) == "table" then
		for _, level in u do
			if num(level) > 0 then
				return true
			end
		end
	end
	return false
end

local function nearPad()
	local r = root()
	return r ~= nil and flat(r.Position, HUB.LaunchPad) <= HUB.LaunchPadRadius
end

local function ui()
	return hud and hud.UI
end

local function petsOpen()
	local u = ui()
	local sm = u and u.ScreenManager
	return sm ~= nil and type(sm.IsOpen) == "function" and sm.IsOpen("Pets") == true
end

-- pets in the bag (not equipped, not in the pen): the only ones PLACE IN PEN can take
local function bagPets()
	local owned = profile().OwnedPets
	if type(owned) ~= "table" then
		return 0
	end
	local away = {}
	for _, uid in (profile().EquippedPets or {}) do
		away[uid] = true
	end
	for _, s in (profile().PlotSlots or {}) do
		if type(s) == "table" and type(s.PetUid) == "string" then
			away[s.PetUid] = true
		end
	end
	local n = 0
	for uid in owned do
		if not away[uid] then
			n += 1
		end
	end
	return n
end

-- true once the player has done step s + 1 (s = finished steps); later progress also counts
local function stepDone(s)
	local fs = State.FlightState
	if s == 0 then
		return flewBefore()
	elseif s == 1 then
		return petsOpen() or petPlaced() or upgraded()
	elseif s == 2 then
		return petPlaced() or upgraded() -- Day 17: the pen is filled by hand now
	elseif s == 3 then
		return AWAY[fs] == true or upgraded()
	elseif s == 4 then
		return upgraded()
	end
	return false
end

-- coach text (<= 34 chars), icon and guide target for step s; nil text = nothing to say right now
local function plan(s)
	if s == 0 then
		-- Day 17: the intro flight is coming (or under way): nothing to say. Only a player whose intro never ran (or a save
		-- from before it that never flew) gets the old pad hints. Day 4: no walk prompt in the first 2 s after the load
		if lp:GetAttribute("IntroPending") == true or (loadedAt and os.clock() - loadedAt < 2) then
			return nil
		end
		if nearPad() then
			return "Step on the pad and hit LAUNCH!", "icon_wings", HUB.LaunchPad
		end
		return "Walk to the Launch Pad", "icon_wings", HUB.LaunchPad
	elseif s == 1 then
		return "Open your Pets bag!", "icon_pets", nil
	elseif s == 2 then
		if bagPets() == 0 and petCount() > 0 then
			return "Unequip your pet to place it", "icon_paw", nil -- its only pet flies with the player
		end
		local plot = num(lp:GetAttribute("AssignedPlotIndex"))
		local target = if WorldConfig.Plots[plot] then WorldConfig.PedestalPosition(plot, 1) else nil
		return "Put your pet in your pen!", "icon_paw", target
	elseif s == 3 then
		return "Fly again from the Launch Pad!", "icon_wings", HUB.LaunchPad
	elseif s == 4 then
		local def = WingsConfig.List[2]
		local need = (if def then num(def.Cost) else 0) - num(lp:GetAttribute("Stardust"))
		if need <= 0 then
			return "New wings! Go to the Wing Shop", "icon_wings", HUB.WingShop
		end
		return "Fly to earn " .. UITheme.fmtShort(need) .. " more Stardust", "icon_stardust", HUB.LaunchPad
	end
	return nil
end

---------------------------------------------------------------------------------------------------------- guides
local function attach(parent, name, pos)
	local a = Instance.new("Attachment")
	a.Name = name
	a.Position = pos
	a.Parent = parent
	return a
end

local function beam(name, a0, a1, w0, w1, t0, t1, parent)
	local b = Instance.new("Beam")
	b.Name = name
	b.Attachment0, b.Attachment1 = a0, a1
	b.Width0, b.Width1 = w0, w1
	b.FaceCamera = true
	b.LightEmission = 0.8
	b.LightInfluence = 0
	b.Segments = 12
	b.Color = ColorSequence.new(GOLD, Color3.new(1, 1, 1))
	b.Transparency = NumberSequence.new(t0, t1)
	b.Enabled = false
	b.Parent = parent
	return b
end

-- Day 8: the cone becomes soft flowing light rays (vfx_godray scrolling up) and the path a soft strip whose bands flow
-- from the player's feet toward the target (vfx_beam_soft, wrapped every 6 studs); a few twinkles rise in the cone
local function dress(b, tx, wrap, speed)
	if not tx then
		return
	end
	b.Texture = tx
	b.TextureMode = if wrap then Enum.TextureMode.Wrap else Enum.TextureMode.Stretch
	b.TextureLength = wrap or 1
	b.TextureSpeed = speed
end

local function ensureGuide()
	if guide.Root and guide.Root.Parent then
		return true
	end
	local cam = workspace.CurrentCamera
	if not cam then
		return false
	end
	local p = Instance.new("Part")
	p.Name = "TutorialGuide"
	p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery, p.CastShadow = true, false, false, false, false
	p.Transparency = 1
	p.Size = Vector3.new(0.2, 0.2, 0.2)
	p.Parent = cam
	guide.Root = p
	guide.PathEnd = attach(p, "PathEnd", Vector3.new(0, 0.6, 0))
	guide.ConeBase = attach(p, "ConeBase", Vector3.new(0, 0.3, 0))
	guide.ConeTop = attach(p, "ConeTop", Vector3.new(0, 36, 0))
	guide.Cone = beam("Cone", guide.ConeBase, guide.ConeTop, 7, 0.8, 0.35, 1, p) -- light cone: wide and bright at the base
	guide.Path = beam("Path", nil, guide.PathEnd, 0.9, 0.9, 0.25, 0.45, p)
	local T = KIT and KIT.T
	if T then
		dress(guide.Cone, T.godray or T.beamSoft, nil, 0.3)
		dress(guide.Path, T.beamSoft, 6, 1.2)
		if T.twinkle then
			guide.Spark = KIT.emitter(guide.ConeBase, {
				tex = T.twinkle,
				book = "loop",
				rate = 5,
				life = NumberRange.new(1.6, 2.4),
				size = KIT.seq({ 0, 1.4, 0 }, 0.3),
				alpha = KIT.seq({ 0.1, 0, 1 }),
				color = ColorSequence.new(Color3.new(1, 1, 1), GOLD),
				speed = NumberRange.new(6, 12),
				spread = Vector2.new(12, 12),
				name = "GuideTwinkle",
			})
		end
	end
	return true
end

-- attachment at the player's feet (re-made after a respawn)
local function foot()
	local r = root()
	if not r then
		return nil
	end
	if not (guide.Foot and guide.Foot.Parent == r) then
		if guide.Foot then
			guide.Foot:Destroy()
		end
		guide.Foot = attach(r, "TutorialFoot", Vector3.new(0, -2.4, 0))
	end
	return guide.Foot
end

local function setGuide(target)
	if not target then
		if guide.Cone then
			guide.Cone.Enabled = false
			guide.Path.Enabled = false
		end
		if guide.Spark then
			guide.Spark.Enabled = false
		end
		return
	end
	if not ensureGuide() then
		return
	end
	if (guide.Root.Position - target).Magnitude > 0.05 then
		guide.Root.CFrame = CFrame.new(target)
	end
	guide.Cone.Enabled = true
	if guide.Spark then -- Day 8: off under ReducedMotion
		guide.Spark.Enabled = not (State and State.Settings and State.Settings.ReducedMotion == true)
	end
	local f = foot()
	local r = root()
	if guide.Path.Attachment0 ~= f then
		guide.Path.Attachment0 = f
	end
	guide.Path.Enabled = f ~= nil and r ~= nil and flat(r.Position, target) > ARRIVED
end

local function clearGuide()
	if guide.Root then
		guide.Root:Destroy()
	end
	if guide.Foot then
		guide.Foot:Destroy()
	end
	guide = {}
end

---------------------------------------------------------------------------------------------------------- HUD
local function setCoach(text, icon)
	if hud and type(hud.SetCoach) == "function" then
		hud.SetCoach(text, icon)
	end
end

local function setChrome(hide, pop)
	if chromeHidden == hide or not hud or type(hud.SetChromeHidden) ~= "function" then
		return
	end
	chromeHidden = hide
	hud.SetChromeHidden(if hide then SECONDARY else nil, pop)
end

---------------------------------------------------------------------------------------------------------- own UI
-- Day 17: ScreenGui "TutorialUI": the intro's steering hint, SKIP TUTORIAL, and a pulsing gold ring parented into the
-- one button the current step wants pressed. Day 19: DisplayOrder 25 (over the HUD at 10 and the launch and training
-- guis at 20 to 22; under the toasts at 30 and the windows at 39 / 40, so nothing here can draw over a window), plus
-- the objective banner, the intro's chapter card and the hub tour's captions.
local tui = {} -- Gui, Hint, HintTitle, HintSub, Skip, RingTarget, Ring
local hintRings, hintFrom = 0, nil
local skipFn = nil -- set below (finish is declared after this section)
local kick = nil -- set below (the deferred tick)

local function reducedMotion()
	return State and State.Settings and State.Settings.ReducedMotion == true
end

-- the HUD's ScreenGui (the banner reads its top-centre pieces; the hub tour switches it off for its 6 s)
local function hudGui()
	local g = hud and type(hud.Gui) == "function" and hud.Gui()
	return if typeof(g) == "Instance" and g:IsA("ScreenGui") then g else nil
end

local function buildUI()
	if tui.Gui and tui.Gui.Parent then
		return true
	end
	local pg = lp:FindFirstChildOfClass("PlayerGui")
	if not pg then
		return false
	end
	local g = UITheme.screenGui(pg, "TutorialUI", 25)
	tui.Gui = g
	-- a piece that cannot build is dropped (the coach line and the plain hint take over)
	if Banner and not pcall(Banner.Mount, g, { State = State, HudGui = hudGui }) then
		Banner = nil
	end
	if Cine and not pcall(Cine.Mount, g, pg, { State = State, Camera = camRef, HudGui = hudGui, OnTourEnd = function()
		kick() -- the banner comes in as the camera lands
	end }) then
		Cine = nil
	end
	local hint = UITheme.frame(g, { Name = "SteerHint", Transparency = 1, Size = UDim2.fromScale(0.8, 0.12), Position = UDim2.fromScale(0.5, 0.24), Visible = false, ZIndex = 5 })
	hint.Interactable = false
	tui.Hint = hint
	tui.HintTitle = UITheme.label(hint, { Name = "Title", Text = "Steer through the rings!", Color = GOLD, Size = UDim2.fromScale(1, 0.6), Position = UDim2.fromScale(0.5, 0.3), ZIndex = 6, Stroke = 0.14, MaxText = 56 })
	tui.HintSub = UITheme.label(hint, { Name = "Controls", Text = "", Size = UDim2.fromScale(1, 0.36), Position = UDim2.fromScale(0.5, 0.8), ZIndex = 6, Stroke = 0.14, MaxText = 34 })
	local skip = UITheme.candyButton(g, {
		Name = "SkipTutorial", Text = "SKIP TUTORIAL", Kind = "Slate", ZIndex = 5,
		Anchor = Vector2.new(0.5, 1), AnchorReason = "bottom centre: clear of the thumbstick and jump corners",
		OnActivated = function()
			if skipFn then
				skipFn()
			end
		end,
	})
	skip.SizeConstraint = Enum.SizeConstraint.RelativeYY
	skip.Visible = false
	tui.Skip = skip
	UITheme.watchLayout(g, function(mt)
		local h = if mt.Touch then 0.07 * mt.M else 0.05 -- touch: >= UITheme.TOUCH_PX (46 px)
		skip.Size = UDim2.fromScale(h * 3.8, h)
		skip.Position = UDim2.fromScale(0.5, 0.975)
	end)
	return true
end

local function steerText()
	local last = UserInputService:GetLastInputType()
	if string.find(last.Name, "Gamepad", 1, true) then
		return "Left stick to steer"
	elseif last == Enum.UserInputType.Touch or (UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled) then
		return "Move the thumbstick to steer"
	end
	return "WASD or arrow keys to steer"
end

-- the pulsing ring inside target (nil removes it); rebuilt only when the target changes
local function setRing(target)
	if tui.RingTarget == target and (target == nil or (tui.Ring and tui.Ring.Parent == target)) then
		return
	end
	if tui.Ring then
		tui.Ring:Destroy()
	end
	tui.RingTarget, tui.Ring = target, nil
	if not target then
		return
	end
	local f = Instance.new("Frame")
	f.Name = "TutorialRing"
	f.AnchorPoint = Vector2.new(0.5, 0.5)
	f.Position = UDim2.fromScale(0.5, 0.5)
	f.Size = UDim2.fromScale(1.14, 1.14)
	f.BackgroundTransparency = 1
	f.ZIndex = target.ZIndex + 8
	f.Interactable = false
	UITheme.corner(f, 0.3)
	local st = UITheme.stroke(f, 0.035, GOLD, Enum.ApplyStrokeMode.Border) -- a share of the ring's size (UIValidate: no pixel strokes)
	f.Parent = target
	tui.Ring = f
	if not reducedMotion() then -- destroying the ring ends the tween
		TweenService:Create(st, TweenInfo.new(0.55, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true), { Transparency = 0.75 }):Play()
	end
end

-- Sidebar's Pets button (the third plate of the left column)
local function petsButton()
	local u = ui()
	local cell = u and u.Sidebar and type(u.Sidebar.Cell) == "function" and u.Sidebar.Cell("Pets")
	local b = cell and cell:FindFirstChild("Pets")
	return if b and b:IsA("GuiButton") then b else nil
end

-- the selected pet card's pen button in the Pets window (PetsScreen "Pen", label PLACE IN PEN / SWAP INTO PEN)
local function penButton()
	local pg = lp:FindFirstChildOfClass("PlayerGui")
	local sg = pg and pg:FindFirstChild("Screens")
	local b = sg and sg:FindFirstChild("Pen", true)
	local l = b and b:IsA("GuiButton") and b.Visible and b:FindFirstChild("Label")
	return if l and l:IsA("TextLabel") and (l.Text == "PLACE IN PEN" or l.Text == "SWAP INTO PEN") then b else nil
end

-- Day 19, the intro flight's opening (an overlay: FlightClient flies the flight as before): letterbox bars at take-off,
-- the chapter card at INTRO_CARD_AT, the steering hint from INTRO_HINT_AT. introToken guards the delayed steps.
local introToken = 0
local introOn = false -- the bars are in
local hintOpen = true -- false while the chapter card still has the screen

local function introFlying()
	local run = State and State.Run
	return State ~= nil and State.FlightState == "Flying" and type(run) == "table" and run.Intro == true
end

-- "FIRST FLIGHT  ·  BREEZE VALLEY" (the first section's name from ZonesConfig)
local function chapter()
	local zone = ZonesConfig.Get(1)
	return "FIRST FLIGHT  ·  " .. string.upper(tostring((zone and zone.Name) or "Breeze Valley"))
end

-- bars and card away, the hint free again; safe to call at any time
local function endIntro()
	introToken += 1
	hintOpen = true
	if introOn then
		introOn = false
		if Cine then
			pcall(Cine.Bars, false)
			pcall(Cine.Title, nil)
		end
	end
end

local function beginIntro()
	endIntro()
	if finished or not (Cine and buildUI() and Cine) then
		return -- no overlay: the hint shows at once, as on Day 17
	end
	local tok = introToken
	introOn, hintOpen = true, false
	pcall(Cine.Bars, true)
	task.delay(INTRO_CARD_AT, function()
		if introToken == tok and introFlying() and Cine then
			pcall(Cine.Title, "CONSTELLATION", chapter(), INTRO_CARD_SECONDS)
		end
	end)
	task.delay(INTRO_HINT_AT, function()
		if introToken == tok then
			hintOpen = true
			kick()
		end
	end)
end

-- the steering hint while the intro flight is in the air (until HINT_RINGS rings or HINT_SECONDS), after the card
local function updateHint()
	local flying = introFlying()
	local on = flying and hintOpen and hintRings < HINT_RINGS and not (hintFrom and os.clock() - hintFrom > HINT_SECONDS)
	if on and not buildUI() then
		return
	end
	if tui.Hint and tui.Hint.Parent then
		if on then
			hintFrom = hintFrom or os.clock()
			tui.HintSub.Text = steerText()
		end
		tui.Hint.Visible = on
	end
	-- the bars leave with the hint, or at once when the flight stalls: the landing reveal brings its own
	if introOn and (not flying or (hintOpen and not on)) then
		endIntro()
	end
end

local function advance(s)
	local now = os.clock()
	if pendingStep == s + 1 and now - pendingAt < RESEND then
		return
	end
	pendingStep, pendingAt = s + 1, now
	if hud and type(hud.HubAction) == "function" then
		hud.HubAction("SetFtueStep", { Step = s + 1 })
	end
end

local function finish()
	finished = true
	setChrome(false, loadedAt ~= nil and os.clock() - loadedAt > 1) -- returning players get their menus without a pop
	setCoach(nil)
	clearGuide()
	setRing(nil)
	endIntro()
	if Cine then
		pcall(Cine.Destroy) -- ends a running hub tour first: camera and HUD back
	end
	if Banner then
		pcall(Banner.Destroy)
	end
	if tui.Gui then
		tui.Gui:Destroy()
		tui.Gui = nil
	end
end

-- Day 19: the objective on the banner (Tutorial/ObjectiveBanner); the HUD's coach line only when that piece is missing.
-- calm = it may be on screen now. The counter runs over the four hub steps, "1/4" .. "4/4".
local function setObjective(calm, s, done, text, icon)
	if Banner and (text or (tui.Gui and tui.Gui.Parent)) and buildUI() and Banner then
		local count = if s >= 1 and s < LAST_STEP then string.format("%d/%d", s, LAST_STEP - 1) else nil
		local ok, err = pcall(Banner.Update, calm, s, done, text, icon, count)
		if ok then
			return
		end
		warn("[TutorialClient] objective banner failed: " .. tostring(err))
		pcall(Banner.Destroy)
		Banner = nil
	end
	if not Banner then
		setCoach(if calm then text else nil, icon)
	end
end

-- Day 19, the hub tour (Tutorial/TutorialCine): once a session, the first time the player stands still in the hub with
-- step 1 open. True while it plays or is about to: the banner and SKIP wait for it. open = hub and the step not done.
local tourDone, tourFrom, tourCalmAt = false, nil, nil
local function updateTour(s, open, now)
	if not Cine then
		return false
	end
	local okOn, playing = pcall(Cine.TourActive)
	if not okOn then
		Cine = nil
		return false
	elseif playing then
		return true
	elseif tourDone then
		return false
	end
	if s > 1 then
		tourDone = true -- past the step it belongs to
		return false
	end
	local pg = lp:FindFirstChildOfClass("PlayerGui")
	if s ~= 1 or not open or (pg and pg:FindFirstChild("LoadingScreen")) then
		tourCalmAt = nil
		return false
	end
	tourFrom = tourFrom or now
	if now - tourFrom > TOUR_WINDOW then
		tourDone = true
		return false
	end
	local hold = now - tourFrom < TOUR_GRACE -- the landing settles first, so the banner never flashes before the tour
	if not (buildUI() and Cine) then
		return false
	end
	local okReady, ready = pcall(Cine.TourReady)
	if not (okReady and ready == true) then
		tourCalmAt = nil
		return hold
	end
	tourCalmAt = tourCalmAt or now
	if now - tourCalmAt < TOUR_CALM then
		return true
	end
	tourDone = true
	local okStart, started = pcall(Cine.StartTour)
	return okStart and started == true
end

-- Day 17 (owner: "skippable"): the remaining steps go to the server in order (it takes +1 a call), so a rejoin stays done
-- and step 5 still sets TutorialDone (and its Overdrive gift)
skipFn = function()
	if finished then
		return
	end
	for k = step() + 1, LAST_STEP do
		if hud and type(hud.HubAction) == "function" then
			hud.HubAction("SetFtueStep", { Step = k })
		end
	end
	finish()
end

---------------------------------------------------------------------------------------------------------- tick
local function tick()
	if finished or not State then
		return
	end
	if lp:GetAttribute("DataLoaded") ~= true then
		return -- the chrome stays as Init left it until the save is here
	end
	updateHint()
	local now = os.clock()
	loadedAt = loadedAt or now
	local s = step()
	if s >= LAST_STEP and tutorialDone() then
		finish()
		return
	end
	-- secondary chrome: hidden before the first upgrade; it pops back in when that happens during play
	setChrome(not tutorialDone() and s < REVEAL_STEP, now - loadedAt > 1)
	local done = stepDone(s)
	if done then
		advance(s)
	end
	local text, icon, target = nil, nil, nil
	local hub = State.FlightState == "Hub"
	if not done and hub then -- hub only; a finished step keeps quiet while the server catches up
		text, icon, target = plan(s)
	end
	-- Day 19: the hub tour takes the screen once; the banner and SKIP wait for it. calm = the hub with nothing over it:
	-- no window, no training, no scene that switched the HUD off (the banner stood in the HUD gui until Day 19)
	local touring = updateTour(s, hub and not done, now)
	local hg = hudGui()
	local calm = hub and not touring and lp:GetAttribute("UIModalOpen") ~= true and lp:GetAttribute("Training") ~= true and (hg == nil or hg.Enabled)
	setObjective(calm, s, done, text, icon)
	setGuide(target)
	-- Day 17: the one button this step wants glows (isolation), and SKIP waits in the hub, away from open windows
	local ring = nil
	if text and s == 1 and not petsOpen() then
		ring = petsButton()
	elseif not done and hub and s == 2 and petsOpen() then
		ring = penButton()
	end
	setRing(ring)
	local skipOn = calm and lp:GetAttribute("IntroPending") ~= true
	if skipOn then
		buildUI()
	end
	if tui.Skip and tui.Skip.Parent then
		tui.Skip.Visible = skipOn
	end
end

local function safeTick()
	local ok, err = pcall(tickFn or tick)
	if not ok then
		warn("[TutorialClient] tick failed: " .. tostring(err))
	end
end

-- coalesce bursts of signals into one deferred check
function kick() -- assigns the forward-declared local
	if queued or finished then
		return
	end
	queued = true
	task.defer(function()
		queued = false
		safeTick()
	end)
end

---------------------------------------------------------------------------------------------------------- QA timeline
-- Studio-only seam (tools/ftue_time.py; IsStudio is false on live servers): the first-run milestones in the QATimeline
-- attribute, in seconds after the character spawned. With the workspace attribute QAFtueAuto = true (set in Edit before
-- Play) it also plays a new player who walks straight to the Launch Pad and launches when the scene is up (AutoTest).
local function qaTimeline()
	if not game:GetService("RunService"):IsStudio() then
		return
	end
	local clock, order = {}, {}
	local function mark(name)
		if clock[name] then
			return
		end
		clock[name] = os.clock()
		table.insert(order, name)
		local t0 = clock.char or clock[order[1]]
		local out = {}
		for _, k in order do
			table.insert(out, string.format("%s=%.2f", k, clock[k] - t0))
		end
		lp:SetAttribute("QATimeline", table.concat(out, " "))
	end
	mark("client")
	local auto = workspace:GetAttribute("QAFtueAuto") == true
	local function drive()
		-- Day 17: a new save's first flight is the intro (FlightServer starts it): nothing to drive
		if not (auto and clock.char and clock.data) or clock.launch or lp:GetAttribute("IntroPending") == true then
			return
		end
		auto = false
		lp:SetAttribute("AutoTest", "1:Perfect")
		local c = lp.Character
		local h = c and c:FindFirstChildOfClass("Humanoid")
		if h and not nearPad() then
			h:MoveTo(HUB.LaunchPad)
		end
	end
	local function onChar(c)
		task.spawn(function()
			if c:WaitForChild("HumanoidRootPart", 20) then
				mark("char")
				drive()
			end
		end)
	end
	if lp.Character then
		onChar(lp.Character)
	end
	lp.CharacterAdded:Connect(onChar)
	local function onData()
		if lp:GetAttribute("DataLoaded") == true then
			mark("data")
			drive()
		end
	end
	lp:GetAttributeChangedSignal("DataLoaded"):Connect(onData)
	onData()
	local flew = false
	State.Signals.FlightStateChanged:Connect(function(new)
		if new == "Aiming" then
			mark("aim")
		elseif new == "Launching" then
			mark("launch")
		elseif new == "Flying" then
			flew = true
			mark("fly")
		elseif new == "Diving" then
			mark("stall")
		elseif new == "Revealing" then
			mark("reveal")
		elseif new == "Hub" and flew then
			mark("hub")
		end
	end)
	local function onPet()
		if petCount() > 0 then
			mark("petOwned")
		end
	end
	lp:GetAttributeChangedSignal("PetCount"):Connect(onPet)
	lp:GetAttributeChangedSignal("QARevealMarks"):Connect(function()
		local m = lp:GetAttribute("QARevealMarks")
		if type(m) == "string" and string.find(m, "catch=", 1, true) then
			mark("petShown")
		end
		if type(m) == "string" and string.find(m, "summary=", 1, true) then
			mark("summary")
		end
	end)
	-- Day 19 seam: the LocalPlayer attribute QATutorial = "tour" plays the hub tour now (its gates still apply; the
	-- result is printed), "card" shows the intro flight's bars and chapter card on the ground
	lp:GetAttributeChangedSignal("QATutorial"):Connect(function()
		local v = lp:GetAttribute("QATutorial")
		if not (Cine and buildUI() and Cine) then
			return
		end
		if v == "tour" then
			print("[TutorialClient] QATutorial tour:", pcall(Cine.StartTour))
		elseif v == "card" then
			pcall(Cine.Bars, true)
			pcall(Cine.Title, "CONSTELLATION", chapter(), INTRO_CARD_SECONDS)
			task.delay(INTRO_CARD_SECONDS + 1, function()
				if not introOn and Cine then
					pcall(Cine.Bars, false)
				end
			end)
		end
	end)
end

---------------------------------------------------------------------------------------------------------- lifecycle
function Tutorial.Init(ctx)
	State = ctx.State
	hud = ctx.Get("HUDController")
	camRef = ctx.Get("CameraController") -- Day 19: the hub tour asks it for the Cutscene mode
	-- before the save loads, keep the secondary chrome away so a new player never sees it flash in
	if lp:GetAttribute("DataLoaded") ~= true then
		setChrome(true, false)
	end
	if Banner then
		setCoach(nil) -- Day 19: the objective banner took the coach line's job; cleared once
	end
	local S = State.Signals
	S.FlightStateChanged:Connect(kick)
	S.ProfileChanged:Connect(kick)
	S.RevealFinished:Connect(kick)
	for _, a in { "DataLoaded", "PetCount", "WingTier", "Stardust", "AssignedPlotIndex", "TutorialDone", "UIModalOpen", "IntroPending", "Training" } do
		lp:GetAttributeChangedSignal(a):Connect(kick)
	end
	local hg = hudGui()
	if hg then -- a scene that switches the HUD off takes the banner and SKIP with it at once
		hg:GetPropertyChangedSignal("Enabled"):Connect(kick)
		local card = hg:FindFirstChild("OfferCard") -- and the banner makes way for the HUD's offer card at once
		if card and card:IsA("GuiObject") then
			card:GetPropertyChangedSignal("Visible"):Connect(kick)
		end
	end
	-- Day 17: the intro's steering hint counts its rings from a fresh start each run. Day 19: the intro flight opens
	-- under the letterbox and the chapter card
	S.RunStarted:Connect(function(run)
		hintRings, hintFrom = 0, nil
		if type(run) == "table" and run.Intro == true then
			pcall(beginIntro)
		end
		kick()
	end)
	S.PickupCollected:Connect(function(item)
		if type(item) == "table" and item.Kind == "Ring" then
			hintRings += 1
			kick()
		end
	end)
	lastStep = step()
	lp:GetAttributeChangedSignal("FtueStep"):Connect(function()
		local s = step()
		-- the first upgrade just finished the core loop: the server raised Overdrive (once per player)
		if lastStep == REVEAL_STEP - 1 and s == REVEAL_STEP and not finished and hud and type(hud.Toast) == "function" then
			hud.Toast("Reward", { Text = string.format("First upgrade! Overdrive is at %d%%", math.floor(num(EventsConfig.Overdrive.TutorialGrant) / math.max(1, num(EventsConfig.Overdrive.Max)) * 100 + 0.5)) })
		end
		lastStep = s
		kick()
	end)
	lp.CharacterAdded:Connect(kick)
	qaTimeline()
end

function Tutorial.Start(ctx)
	local wrap = ctx and ctx.PerfStats and ctx.PerfStats.Wrap
	tickFn = if wrap then wrap("TutorialClient", tick) else tick
	local t0 = os.clock()
	while not finished do
		safeTick()
		if lp:GetAttribute("DataLoaded") ~= true and os.clock() - t0 > 20 then
			setChrome(false, false) -- the save never arrived: never leave the menus hidden
		end
		task.wait(0.25)
	end
end

return Tutorial
