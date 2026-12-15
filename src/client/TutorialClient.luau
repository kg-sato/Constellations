--!nocheck
-- TutorialClient (S5, Wave 3): progressive FTUE, GDD 6A (0-180 s). FtueStep (server; replicated attribute + snapshot)
-- counts the finished steps. This module watches real events (attributes, signals, the player's position) and sends
-- HubAction "SetFtueStep" { Step = n + 1 } one step at a time, never on a timer, so a rejoin resumes from FtueStep:
--   0 -> 1  walk to the Launch Pad   (within LaunchPadRadius, or already aiming / flying)
--   1 -> 2  first launch             (FlightState Launching / Flying / Diving / Revealing)
--   2 -> 3  first landing pet        (PetCount > 0)
--   3 -> 4  pet on a pedestal        (any PlotSlots[i].PetUid; the Pets screen "PLACE ON #1" flow counts)
--   4 -> 5  first upgrade            (WingTier >= 2 or any Levels; the server then sets TutorialDone and
--                                     raises Overdrive to EventsConfig.Overdrive.TutorialGrant)
--   5 -> 6  Overdrive used once      (OverdriveRemaining > 0; "Tap ⚡ to activate Overdrive!" shows once it is full)
-- Later progress counts for earlier steps, so a returning player skips ahead. One short coach pill at a time
-- (HUDController.SetCoach: top centre, hub only, <= 34 characters, no red, no modal), plus a gold path beam from the
-- player's feet and a light cone over the target (client-only parts under the camera: Launch Pad, the player's own
-- Pedestal 1, the Wing Shop). The Shop / Index / Daily sidebar cells (and the Pets screen AUTO button) stay hidden until
-- step 5, then pop back in (HUDController.SetChromeHidden). Nothing shows once TutorialDone and FtueStep >= 6.
-- No per-frame work: a 4 Hz check (PerfStats "TutorialClient") plus deferred kicks from signals and attributes.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = ReplicatedStorage:WaitForChild("Config")
local UITheme = require(Shared:WaitForChild("UI"):WaitForChild("UITheme"))
local WorldConfig = require(Config:WaitForChild("WorldConfig"))
local WingsConfig = require(Config:WaitForChild("WingsConfig"))
local EventsConfig = require(Config:WaitForChild("EventsConfig"))

local Tutorial = {}
-- Day 8 (Flight/FXKit): textures for the guide once uploaded (nil = the plain Day 3 beams, as before)
local okKit, FXKit = pcall(function()
	return require(script.Parent:WaitForChild("Flight"):WaitForChild("FXKit", 5))
end)
local KIT = if okKit and type(FXKit) == "table" then FXKit else nil

local HUB = WorldConfig.Hub
local LAST_STEP = 6
local REVEAL_STEP = 5 -- secondary chrome comes back with the first upgrade
local SECONDARY = { Shop = true, Daily = true } -- Day 14: the Index button stays (it replaced VIEW ODDS)
local AWAY = { Launching = true, Flying = true, Diving = true, Revealing = true }
local RESEND = 3 -- seconds before an unanswered SetFtueStep is sent again
local ARRIVED = 9 -- studs: the path beam hides once the player stands at the target (the cone stays)
local GOLD = Color3.fromRGB(255, 214, 90)

local lp = Players.LocalPlayer
local State, hud = nil, nil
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

local baseShownAt = nil -- os.clock() when the base hint (step 3) first showed

-- true once the player has done step s + 1 (s = finished steps); later progress also counts
local function stepDone(s)
	local fs = State.FlightState
	if s == 0 then
		return fs ~= "Hub" or nearPad() or flewBefore()
	elseif s == 1 then
		return AWAY[fs] == true or flewBefore()
	elseif s == 2 then
		return petCount() > 0 or petPlaced()
	elseif s == 3 then
		-- the pedestals fill themselves (Day 9), so this hint only has to be read: 5 s on screen
		return upgraded() or (baseShownAt ~= nil and os.clock() - baseShownAt > 5)
	elseif s == 4 then
		return upgraded()
	elseif s == 5 then
		return num(lp:GetAttribute("OverdriveRemaining")) > 0
	end
	return false
end

-- coach text (<= 34 chars), icon and guide target for step s; nil text = nothing to say right now
local function plan(s)
	if s == 0 then
		-- Day 4: the server puts a player who has never flown on the pad right after the spawn; no walk prompt meanwhile
		if not flewBefore() and loadedAt and os.clock() - loadedAt < 2 then
			return nil
		end
		return "Walk to the Launch Pad", "icon_wings", HUB.LaunchPad
	elseif s == 1 then
		return "Step on the pad and hit LAUNCH!", "icon_wings", HUB.LaunchPad
	elseif s == 2 then
		return "Fly and land to find a pet!", "icon_paw", HUB.LaunchPad
	elseif s == 3 then
		local plot = num(lp:GetAttribute("AssignedPlotIndex"))
		local target = if WorldConfig.Plots[plot] then WorldConfig.PlotCFrame(plot) * Vector3.new(0, WorldConfig.PLOT_TOP_Y, -6) else nil -- just inside the gate
		return "Pets earn Stardust in your pen!", "icon_paw", target
	elseif s == 4 then
		local def = WingsConfig.List[2]
		local need = (if def then num(def.Cost) else 0) - num(lp:GetAttribute("Stardust"))
		if need <= 0 then
			return "New wings! Go to the Wing Shop", "icon_wings", HUB.WingShop
		end
		return "Fly to earn " .. UITheme.fmtShort(need) .. " more Stardust", "icon_stardust", HUB.LaunchPad
	elseif s == 5 then
		if num(lp:GetAttribute("OverdriveCharge")) >= num(EventsConfig.Overdrive.Max) then
			return "Tap ⚡ to activate Overdrive!", "icon_overdrive", nil
		end
		return nil -- Overdrive fills while flying; the HUD button shows the %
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
end

---------------------------------------------------------------------------------------------------------- tick
local function tick()
	if finished or not State then
		return
	end
	if lp:GetAttribute("DataLoaded") ~= true then
		return -- the chrome stays as Init left it until the save is here
	end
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
	if not done and State.FlightState == "Hub" then -- hub only; a finished step keeps quiet while the server catches up
		text, icon, target = plan(s)
		if s == 3 and text then
			baseShownAt = baseShownAt or now
		end
	end
	setCoach(text, icon)
	setGuide(target)
end

local function safeTick()
	local ok, err = pcall(tickFn or tick)
	if not ok then
		warn("[TutorialClient] tick failed: " .. tostring(err))
	end
end

-- coalesce bursts of signals into one deferred check
local function kick()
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
		if not (auto and clock.char and clock.data) or clock.launch then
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
end

---------------------------------------------------------------------------------------------------------- lifecycle
function Tutorial.Init(ctx)
	State = ctx.State
	hud = ctx.Get("HUDController")
	-- before the save loads, keep the secondary chrome away so a new player never sees it flash in
	if lp:GetAttribute("DataLoaded") ~= true then
		setChrome(true, false)
	end
	local S = State.Signals
	S.FlightStateChanged:Connect(kick)
	S.ProfileChanged:Connect(kick)
	S.RevealFinished:Connect(kick)
	for _, a in { "DataLoaded", "PetCount", "WingTier", "Stardust", "OverdriveCharge", "OverdriveRemaining", "AssignedPlotIndex", "TutorialDone" } do
		lp:GetAttributeChangedSignal(a):Connect(kick)
	end
	lastStep = step()
	lp:GetAttributeChangedSignal("FtueStep"):Connect(function()
		local s = step()
		-- the first upgrade just finished the core loop: the server raised Overdrive (once per player)
		if lastStep == REVEAL_STEP - 1 and s == REVEAL_STEP and hud and type(hud.Toast) == "function" then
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
